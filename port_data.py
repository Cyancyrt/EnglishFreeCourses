"""Rebuild a portable indexed review catalog; never automatically approve content."""
import argparse, csv, json, re, sqlite3, pathlib, unicodedata, hashlib, wave
import governance
ROOT=pathlib.Path(__file__).resolve().parent
FIELDS={'pronunciation':'word','pos_lexicon':'word','vocabulary':'word','collocation':'collocation','idiom':'idiom','phrasal_verb':'phrasal_verb','confused_word':'word','verb_form':'verb','sentence':'text','passage':'title','lesson':'title','transcript':'title'}
SKILLS={'pronunciation':'speaking','pos_lexicon':'grammar','sentence':'grammar','lexical':'vocabulary','verb_form':'grammar','passage':'reading','lesson':'grammar','transcript':'listening'}
LEVELS={'A1','A2','B1','B2','C1','C2'}
def norm(s):return unicodedata.normalize('NFC',s).strip().casefold()
def rebuild(db):
 db.execute('PRAGMA foreign_keys=ON')
 with db:
  db.execute('BEGIN IMMEDIATE')
  db.execute('DROP VIEW IF EXISTS reviewed_content')
  db.execute('DROP TABLE IF EXISTS learning_catalog')
  db.execute('''CREATE TABLE learning_catalog(content_id TEXT PRIMARY KEY REFERENCES content(id) ON DELETE CASCADE, lookup_key TEXT NOT NULL, skill TEXT NOT NULL, cefr TEXT CHECK(cefr IN ('A1','A2','B1','B2','C1','C2')), topic TEXT, quality_flags TEXT NOT NULL, review_status TEXT NOT NULL CHECK(review_status IN ('pending','approved','rejected')), exam_scope TEXT NOT NULL DEFAULT 'unassigned', raw_fingerprint TEXT NOT NULL)''')
  for id,kind,raw,fingerprint in db.execute('SELECT id,kind,payload_json,'+governance.RAW_FP+' FROM content c'):
   d=json.loads(raw); key=norm(str(d.get(FIELDS.get(kind,''),'') or '')); flags=[]
   if kind=='lexical':key=id
   if not key:flags.append('missing_lookup')
   if kind in ('pronunciation','pos_lexicon') and not re.fullmatch(r"[a-z]+(?:[-'][a-z]+)*",key):flags.append('nonstandard_word_shape')
   level=d.get('level') if d.get('level') in LEVELS else None
   if level is None:flags.append('unverified_cefr')
   if kind=='pronunciation':
    phones=d.get('arpabet','').split();vowels=sum(p[-1:].isdigit() for p in phones)
    if not phones or vowels!=int(d.get('syllables',-1)):flags.append('invalid_pronunciation')
   db.execute('INSERT INTO learning_catalog VALUES (?,?,?,?,?,?,?,?,?)',(id,key,(d.get('skill') if kind=='lesson' and d.get('skill') in ('grammar','vocabulary','reading','listening','writing','speaking') else SKILLS.get(kind,'vocabulary')),level,d.get('topic'),json.dumps(flags),'pending','unassigned',fingerprint))
  db.execute('CREATE INDEX catalog_lookup ON learning_catalog(lookup_key,skill)')
  db.execute('CREATE INDEX catalog_skill ON learning_catalog(skill,review_status,cefr)')
  db.execute('DROP VIEW IF EXISTS reviewed_content')
  db.execute("CREATE VIEW reviewed_content AS SELECT c.*,l.lookup_key,l.skill,l.cefr,l.topic,l.exam_scope FROM content c JOIN learning_catalog l ON l.content_id=c.id WHERE l.review_status='approved' AND c.status='approved'")
  # Explicitly separate drafts from real imported records.
  db.execute('''CREATE TABLE IF NOT EXISTS draft_items(id TEXT PRIMARY KEY, kind TEXT NOT NULL, skill TEXT NOT NULL, exam_scope TEXT NOT NULL, payload_json TEXT NOT NULL, status TEXT NOT NULL CHECK(status IN ('pending','approved','rejected')), origin TEXT NOT NULL)''')
  items=json.loads((ROOT/'data/draft_items.json').read_text(encoding='utf-8'))
  validate_items(items)
  for item in items:
   db.execute('INSERT INTO draft_items VALUES (?,?,?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET kind=excluded.kind,skill=excluded.skill,exam_scope=excluded.exam_scope,payload_json=excluded.payload_json,status=CASE WHEN draft_items.payload_json=excluded.payload_json AND draft_items.kind=excluded.kind AND draft_items.skill=excluded.skill AND draft_items.exam_scope=excluded.exam_scope THEN draft_items.status ELSE excluded.status END,origin=excluded.origin',(item['id'],item['kind'],item['skill'],item['exam_scope'],json.dumps(item['payload'],ensure_ascii=False),'pending','original AI-authored draft; not scraped'))
  db.execute('CREATE TEMP TABLE IF NOT EXISTS draft_current(id TEXT PRIMARY KEY)')
  db.execute('DELETE FROM draft_current')
  db.executemany('INSERT INTO draft_current VALUES (?)',[(x['id'],) for x in items])
  db.execute("DELETE FROM draft_items WHERE id NOT LIKE 'p3-%' AND id NOT LIKE 'p4-%' AND id NOT LIKE 'p5-%' AND id NOT LIKE 'p6-%' AND id NOT LIKE 'p7-%' AND id NOT IN (SELECT id FROM draft_current)")
  governance.setup(db)
  # User-facing candidate list is a separate table; no claim of validated CEFR.
  db.execute('DROP TABLE IF EXISTS starter_words')
  db.execute('CREATE TABLE starter_words(word TEXT PRIMARY KEY, topic TEXT NOT NULL, pronunciation_count INTEGER NOT NULL, pos_count INTEGER NOT NULL, status TEXT NOT NULL)')
  with (ROOT/'data/starter_words.csv').open(encoding='utf-8') as f:
   for r in csv.DictReader(f):
    word=r['word']; n=db.execute("SELECT count(*) FROM learning_catalog l JOIN content c ON c.id=l.content_id WHERE lookup_key=? AND c.kind='pronunciation'",(word,)).fetchone()[0]
    m=db.execute("SELECT count(*) FROM learning_catalog l JOIN content c ON c.id=l.content_id WHERE lookup_key=? AND c.kind='pos_lexicon'",(word,)).fetchone()[0]
    db.execute('INSERT INTO starter_words VALUES (?,?,?,?,?)',(word,r['topic'],n,m,'pending'))
 return audit(db)
def validate_items(items):
 byid={x['id']:x for x in items}
 if len(byid)!=len(items): raise ValueError('Duplicate draft ID')
 stems=set()
 for item in items:
  p=item['payload']; kind=item['kind']
  if kind=='question':
   opts=p['options']; stem=norm(p['stem'])
   if not stem or stem in stems or len(opts)!=4 or len({norm(x) for x in opts})!=4 or any(not x.strip() for x in opts) or type(p['answer_index']) is not int or not 0<=p['answer_index']<4 or not p['explanation'].strip(): raise ValueError('Invalid or duplicate question '+item['id'])
   stems.add(stem)
   sid=p.get('stimulus_id')
   if sid and (sid not in byid or byid[sid]['kind'] not in ('passage','transcript') or byid[sid]['skill']!=item['skill']): raise ValueError('Invalid stimulus reference')
  elif kind=='transcript' and p.get('audio_path'):
   path=(ROOT/p['audio_path']).resolve()
   if not path.is_relative_to(ROOT/'data/audio') or hashlib.sha256(path.read_bytes()).hexdigest()!=p.get('audio_sha256'): raise ValueError('Invalid audio checksum or path')
   with wave.open(str(path)) as f:
    if f.getnframes()<=0: raise ValueError('Empty audio')
  elif kind=='lesson' and not (p.get('title') and p.get('body')): raise ValueError('Empty lesson')
  elif kind=='prompt' and not (p.get('prompt') and p.get('rubric')): raise ValueError('Empty prompt')
  elif kind=='passage' and not p.get('text'): raise ValueError('Empty passage')
def audit(db):
 return {'integrity':db.execute('PRAGMA integrity_check').fetchone()[0],'foreign_key_violations':len(db.execute('PRAGMA foreign_key_check').fetchall()),'staging_by_source':dict(db.execute('SELECT source_id,count(*) FROM content GROUP BY 1')),'catalog_rows':db.execute('SELECT count(*) FROM learning_catalog').fetchone()[0],'approved':db.execute('SELECT count(*) FROM reviewed_content').fetchone()[0],'draft_counts':dict(db.execute('SELECT kind,count(*) FROM draft_items GROUP BY 1')),'starter_words':db.execute('SELECT count(*) FROM starter_words').fetchone()[0],'starter_with_pronunciation':db.execute('SELECT count(*) FROM starter_words WHERE pronunciation_count>0').fetchone()[0],'starter_with_pos':db.execute('SELECT count(*) FROM starter_words WHERE pos_count>0').fetchone()[0],'quality_flags':dict(db.execute('SELECT j.value,count(*) FROM learning_catalog,json_each(quality_flags) j GROUP BY 1'))}
def main():
 p=argparse.ArgumentParser();p.add_argument('--db',type=pathlib.Path,default=ROOT/'output/content.sqlite');a=p.parse_args()
 with sqlite3.connect(a.db) as db: report=rebuild(db)
 (a.db.parent/'quality_report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
if __name__=='__main__':main()
