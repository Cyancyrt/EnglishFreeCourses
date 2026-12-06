"""Preview-only lexical reference; no fabricated definitions or CEFR levels."""
import unicodedata
from .core import connect
from .vocab_guide import notes
from .pronunciation import ipa_variants, audio_url
from .word_enrichment import enrichment
SOURCE='Open English WordNet 2025; Open English Wordnet Community; derived from Princeton WordNet; CC BY 4.0'
URL='https://en-word.net/static/english-wordnet-2025.xml.gz'

def normalize(text):return unicodedata.normalize('NFC',text).strip().casefold()

def available(db):return db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='ep_dict_meta'").fetchone() is not None

def word_senses(db, word, limit=8):
    if not available(db):return []
    ranked=db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='ep_dict_order'").fetchone()
    join=' LEFT JOIN ep_dict_order o ON o.word=l.word AND o.synset=l.synset' if ranked else ''
    # Source lexical-entry order within POS; this is not a frequency ranking.
    order="CASE s.pos WHEN 'n' THEN 0 WHEN 'v' THEN 1 WHEN 'a' THEN 2 WHEN 's' THEN 2 WHEN 'r' THEN 3 ELSE 4 END,"+('coalesce(o.rank,2147483647),' if ranked else '')+'s.synset'
    sql='SELECT s.pos,s.definition,s.examples,s.synset, (SELECT group_concat(word, ", ") FROM (SELECT word FROM ep_dict_links WHERE synset=s.synset AND word<>? ORDER BY word LIMIT 8)) synonyms FROM ep_dict_links l JOIN ep_dict_senses s USING(synset)'+join+' WHERE l.word=? ORDER BY '+order+' LIMIT ?'
    rows=[dict(s) for s in db.execute(sql,(word,word,limit))]
    if db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='ep_dict_relations'").fetchone():
        for row in rows:
            row['antonyms']=[r[0] for r in db.execute("SELECT DISTINCT target FROM ep_dict_relations WHERE word=? AND synset=? AND relation='antonym' ORDER BY target LIMIT 12",(word,row['synset']))]
            row['derivations']=[r[0] for r in db.execute("SELECT DISTINCT target FROM ep_dict_relations WHERE word=? AND synset=? AND relation='derivation' ORDER BY target LIMIT 12",(word,row['synset']))]
    return rows

def search(path,mode,q='',offset=0,limit=24,defined=False):
    empty={'items':[],'total':0,'offset':offset,'limit':limit,'words':0,'defined_words':0,'senses':0,'source':SOURCE,'source_url':URL,'status':'not_installed'}
    if mode!='preview':return dict(empty,status='preview_only')
    q=normalize(q)
    with connect(path,True) as db:
        if not available(db):return empty
        meta=dict(db.execute('SELECT key,value FROM ep_dict_meta').fetchall())
        where='w.word>=? AND w.word<?';args=[q,q+'\U0010ffff']
        if defined:where+=' AND w.sense_count>0'
        total=db.execute('SELECT count(*) FROM ep_dict_words w WHERE '+where,args).fetchone()[0]
        items=[]
        for w in db.execute('SELECT w.* FROM ep_dict_words w WHERE '+where+' ORDER BY w.word LIMIT ? OFFSET ?',args+[limit,offset]):
            item=dict(w);item['learner_notes']=notes(w['word']);item['senses']=word_senses(db,w['word'],-1 if q and w['word']==q else 4)
            # Raw lexicon is separate; these forms may include inflections and proper names.
            item['pronunciations']=[r[0] for r in db.execute("SELECT DISTINCT json_extract(c.payload_json,'$.arpabet') FROM learning_catalog l JOIN content c ON c.id=l.content_id WHERE l.lookup_key=? AND c.kind='pronunciation' LIMIT 4",(w['word'],)) if r[0]]
            item['pos_tags']=[r[0] for r in db.execute("SELECT DISTINCT json_extract(c.payload_json,'$.pos_tag') FROM learning_catalog l JOIN content c ON c.id=l.content_id WHERE l.lookup_key=? AND c.kind='pos_lexicon' LIMIT 6",(w['word'],)) if r[0]]
            item['ipa']=ipa_variants(item['pronunciations']);item.update(enrichment(w['word']));item['audio_url']=audio_url(w['word']);items.append(item)
        return dict(empty,items=items,total=total,words=int(meta['words']),defined_words=int(meta['defined_words']),senses=int(meta['senses']),status=meta['status'],source=meta['source'],source_url=meta['source_url'])
