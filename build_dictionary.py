"""Build offline vocabulary index and import versioned Open English WordNet.
Usage: python build_dictionary.py [--download | --xml FILE]. Local-only mode is explicit.
"""
import argparse,gzip,hashlib,json,re,sqlite3,urllib.request,xml.etree.ElementTree as ET
from pathlib import Path
from contextlib import closing
from englishpro.dictionary import normalize,URL,SOURCE
ROOT=Path(__file__).resolve().parent
MAX=200*1024**2

EXPECTED_SHA256='9ca6d1dcb75f822fdd66617f7d9da48142ace38dd544d6ad5e2feca1674ad3fe'
MIRROR='https://github.com/globalwordnet/english-wordnet/releases/download/2025-edition/english-wordnet-2025.xml.gz'

def download(dest):
    import subprocess
    dest.parent.mkdir(parents=True,exist_ok=True)
    def valid(p):return p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()==EXPECTED_SHA256
    if valid(dest):return dest
    temp=dest.with_suffix('.part');errors=[]
    try:
        for url in (MIRROR,URL):
            try:
                temp.unlink(missing_ok=True)
                subprocess.run(['curl','--fail','--location','--retry','2','--retry-all-errors','--connect-timeout','30','--max-time','300','--max-filesize',str(32*1024**2),'--output',str(temp),url],check=True)
                if not valid(temp):raise ValueError('Official release checksum mismatch')
                temp.replace(dest);return dest
            except (OSError,ValueError,subprocess.CalledProcessError) as e:errors.append(str(e))
        raise RuntimeError('WordNet download failed. Upload the exact official release asset to '+str(dest)+'; '+ '; '.join(errors))
    finally:temp.unlink(missing_ok=True)

def load_xml(db,path):
    with gzip.open(path,'rb') as f:raw=f.read(MAX+1)
    if len(raw)>MAX or b'<!ENTITY' in raw.upper():raise ValueError('Unsafe or oversized XML')
    root=ET.fromstring(raw)
    def tag(e):return e.tag.rsplit('}',1)[-1]
    # WN-LMF: lexical entries point to synsets by ID. Definitions/examples live in synsets.
    senses=[];links=[];ranks=[];sense_ids={};relations=[]
    for el in root.iter():
        if tag(el)=='Synset':
            sid=el.get('id');pos=el.get('partOfSpeech','')
            defs=[' '.join(''.join(c.itertext()).split()) for c in el if tag(c)=='Definition'];defs=[x for x in defs if x]
            examples=[' '.join(''.join(c.itertext()).split()) for c in el if tag(c)=='Example']
            if sid and defs:senses.append((sid,pos,' / '.join(defs),json.dumps(examples,ensure_ascii=False)))
        elif tag(el)=='LexicalEntry':
            lemma=next((c for c in el if tag(c)=='Lemma'),None)
            if lemma is None:continue
            word=normalize(lemma.get('writtenForm','').replace('_',' '))
            if not word or len(word)>120:continue
            for rank,s in enumerate(c for c in el if tag(c)=='Sense'):
                if s.get('synset'):
                    links.append((word,s.get('synset')));ranks.append((word,s.get('synset'),rank))
                    if s.get('id'):sense_ids[s.get('id')]=(word,s.get('synset'))
                    for rel in s:
                        if tag(rel)=='SenseRelation' and rel.get('relType') in ('antonym','derivation') and rel.get('target'):
                            relations.append((word,s.get('synset'),rel.get('relType'),rel.get('target')))
    db.executemany('INSERT INTO ep_dict_senses VALUES (?,?,?,?)',senses)
    db.executemany('INSERT OR IGNORE INTO ep_dict_links SELECT ?,synset FROM ep_dict_senses WHERE synset=?',links)
    db.executemany('INSERT OR IGNORE INTO ep_dict_order SELECT ?,synset,? FROM ep_dict_senses WHERE synset=?',((w,r,s) for w,s,r in ranks))
    db.executemany('INSERT OR IGNORE INTO ep_dict_relations SELECT ?,synset,?,? FROM ep_dict_senses WHERE synset=?',((w,rel,sense_ids[target][0],sid) for w,sid,rel,target in relations if target in sense_ids and sense_ids[target][0]!=w))
    db.execute('INSERT OR IGNORE INTO ep_dict_words(word,cmu,pos,sense_count) SELECT DISTINCT word,0,0,0 FROM ep_dict_links')
    db.execute('UPDATE ep_dict_words SET sense_count=(SELECT count(*) FROM ep_dict_links WHERE word=ep_dict_words.word)')

def build(db_path,xml=None,min_words=100000,min_definitions=100000):
    with closing(sqlite3.connect(db_path)) as db, db:
        db.execute('BEGIN IMMEDIATE')
        for name in ('ep_dict_relations','ep_dict_order','ep_dict_links','ep_dict_senses','ep_dict_words','ep_dict_meta'):db.execute('DROP TABLE IF EXISTS '+name)
        db.execute('CREATE TABLE ep_dict_words(word TEXT PRIMARY KEY,cmu INTEGER NOT NULL,pos INTEGER NOT NULL,sense_count INTEGER NOT NULL) WITHOUT ROWID')
        db.execute('CREATE TABLE ep_dict_senses(synset TEXT PRIMARY KEY,pos TEXT NOT NULL,definition TEXT NOT NULL,examples TEXT NOT NULL) WITHOUT ROWID')
        db.execute('CREATE TABLE ep_dict_links(word TEXT NOT NULL,synset TEXT NOT NULL,PRIMARY KEY(word,synset)) WITHOUT ROWID')
        db.execute('CREATE TABLE ep_dict_order(word TEXT NOT NULL,synset TEXT NOT NULL,rank INTEGER NOT NULL,PRIMARY KEY(word,synset)) WITHOUT ROWID')
        db.execute('CREATE TABLE ep_dict_relations(word TEXT NOT NULL,synset TEXT NOT NULL,relation TEXT NOT NULL,target TEXT NOT NULL,PRIMARY KEY(word,synset,relation,target)) WITHOUT ROWID')
        db.execute('CREATE INDEX ep_dict_synonyms ON ep_dict_links(synset,word)')
        db.execute('CREATE TABLE ep_dict_meta(key TEXT PRIMARY KEY,value TEXT NOT NULL)')
        # Use actual bundled CMU/POS lexicon, not generated words.
        db.executemany('INSERT INTO ep_dict_words VALUES(?,?,?,0)',((w,int(c),int(p)) for w,c,p in db.execute("SELECT l.lookup_key, max(c.kind='pronunciation'),max(c.kind='pos_lexicon') FROM learning_catalog l JOIN content c ON c.id=l.content_id WHERE c.kind IN ('pronunciation','pos_lexicon') GROUP BY l.lookup_key") if re.fullmatch(r"[a-z]+(?:[-'][a-z]+)*",w)))
        if xml:load_xml(db,xml)
        db.execute('CREATE INDEX ep_dict_defined ON ep_dict_words(word) WHERE sense_count>0')
        words,defined=db.execute('SELECT count(*),coalesce(sum(sense_count>0),0) FROM ep_dict_words').fetchone();senses=db.execute('SELECT count(*) FROM ep_dict_senses').fetchone()[0]
        if words<min_words or (xml and defined<min_definitions):raise ValueError(f'Insufficient coverage: {words} indexed forms, {defined} defined forms')
        meta=dict(words=words,defined_words=defined,senses=senses,status='wordnet_imported' if xml else 'local_forms_only',source=SOURCE if xml else 'Bundled CMUdict and TextBlob POS lexicon',source_url=URL if xml else '',xml_sha256=hashlib.sha256(Path(xml).read_bytes()).hexdigest() if xml else '')
        db.executemany('INSERT INTO ep_dict_meta VALUES(?,?)',[(k,str(v)) for k,v in meta.items()]);db.commit()
        return meta

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);g=p.add_mutually_exclusive_group();g.add_argument('--download',action='store_true');g.add_argument('--xml',type=Path);a=p.parse_args();xml=download(ROOT/'output/raw/english-wordnet-2025.xml.gz') if a.download else a.xml
    print(json.dumps(build(ROOT/'output/content.sqlite',xml),indent=2,ensure_ascii=False))
