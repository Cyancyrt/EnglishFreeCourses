"""Local operator review, append-only evidence log; not a multi-user authorization layer."""
import argparse, sqlite3, pathlib, json, datetime
ROOT=pathlib.Path(__file__).resolve().parent
RAW_FP="json_array(c.sha256,c.source_id,c.kind,c.source_url,c.license,c.attribution)"
DRAFT_FP="json_array(d.kind,d.skill,d.exam_scope,d.payload_json,d.origin,(SELECT json_array(s.kind,s.skill,s.exam_scope,s.payload_json,s.origin) FROM draft_items s WHERE s.id=json_extract(d.payload_json,'$.stimulus_id')))"

def setup(db):
 db.execute('''CREATE TABLE IF NOT EXISTS review_events(event_id INTEGER PRIMARY KEY AUTOINCREMENT, target_type TEXT NOT NULL CHECK(target_type IN ('raw','draft')), target_id TEXT NOT NULL, fingerprint TEXT NOT NULL, dimension TEXT NOT NULL CHECK(dimension IN ('rights','pedagogy')), decision TEXT NOT NULL CHECK(decision IN ('approved','rejected')), reviewer TEXT NOT NULL, evidence TEXT NOT NULL, created_at TEXT NOT NULL)''')
 db.execute("CREATE TRIGGER IF NOT EXISTS review_no_update BEFORE UPDATE ON review_events BEGIN SELECT RAISE(ABORT,'append only'); END")
 db.execute("CREATE TRIGGER IF NOT EXISTS review_no_delete BEFORE DELETE ON review_events BEGIN SELECT RAISE(ABORT,'append only'); END")
 db.execute('CREATE INDEX IF NOT EXISTS review_lookup ON review_events(target_type,target_id,fingerprint,dimension,event_id)')
 for name in ('reviewed_drafts','approved_draft_base','reviewed_content','review_targets','effective_review'):
  db.execute('DROP VIEW IF EXISTS '+name)
 db.execute('''CREATE VIEW effective_review AS SELECT e.* FROM review_events e WHERE e.event_id=(SELECT max(x.event_id) FROM review_events x WHERE x.target_type=e.target_type AND x.target_id=e.target_id AND x.fingerprint=e.fingerprint AND x.dimension=e.dimension)''')
 db.execute(f'''CREATE VIEW review_targets AS SELECT 'raw' AS target_type,c.id AS target_id,{RAW_FP} AS fingerprint FROM content c UNION ALL SELECT 'draft',d.id,{DRAFT_FP} FROM draft_items d''')
 approved="(SELECT count(DISTINCT lower(trim(e.reviewer))) FROM effective_review e WHERE e.target_type=t.target_type AND e.target_id=t.target_id AND e.fingerprint=t.fingerprint AND e.decision='approved')=2"
 db.execute(f'''CREATE VIEW reviewed_content AS SELECT c.*,l.lookup_key,l.skill,l.cefr,l.topic,l.exam_scope FROM content c JOIN learning_catalog l ON l.content_id=c.id AND l.raw_fingerprint={RAW_FP} JOIN review_targets t ON t.target_type='raw' AND t.target_id=c.id WHERE {approved} AND c.license IN ('CC0-1.0','CC-BY-4.0','CC-BY-3.0','CC-BY-2.0-FR','CC-BY-SA-4.0','Public-Domain','LicenseRef-CMUdict','MIT AND CC-BY-3.0')''')
 db.execute(f'''CREATE VIEW approved_draft_base AS SELECT d.* FROM draft_items d JOIN review_targets t ON t.target_type='draft' AND t.target_id=d.id WHERE {approved}''')
 db.execute('''CREATE VIEW reviewed_drafts AS SELECT d.* FROM approved_draft_base d WHERE (d.kind NOT IN ('question','exercise') OR json_extract(d.payload_json,'$.stimulus_id') IS NULL OR EXISTS(SELECT 1 FROM approved_draft_base s WHERE s.id=json_extract(d.payload_json,'$.stimulus_id') AND (s.kind='passage' OR (s.kind='transcript' AND json_extract(s.payload_json,'$.audio_sha256') IS NOT NULL)))) AND (d.kind!='transcript' OR json_extract(d.payload_json,'$.audio_sha256') IS NOT NULL)''')

def decide(db, target_type, target_id, dimension, decision, reviewer, evidence):
 if not reviewer.strip() or not evidence.strip(): raise ValueError('Reviewer and evidence are required')
 if dimension not in ('rights','pedagogy') or decision not in ('approved','rejected'): raise ValueError('Invalid decision')
 row=db.execute('SELECT fingerprint FROM review_targets WHERE target_type=? AND target_id=?',(target_type,target_id)).fetchone()
 if not row: raise ValueError('Unknown target')
 if target_type=='raw' and dimension=='rights' and decision=='approved':
  license=db.execute('SELECT license FROM content WHERE id=?',(target_id,)).fetchone()[0]
  if license not in ('CC0-1.0','CC-BY-4.0','CC-BY-3.0','CC-BY-2.0-FR','CC-BY-SA-4.0','Public-Domain','LicenseRef-CMUdict','MIT AND CC-BY-3.0'): raise ValueError('Restricted license; cannot approve for production')
 if decision=='approved' and db.execute("SELECT 1 FROM effective_review WHERE target_type=? AND target_id=? AND fingerprint=? AND dimension!=? AND decision='approved' AND lower(trim(reviewer))=lower(trim(?))",(target_type,target_id,row[0],dimension,reviewer)).fetchone(): raise ValueError('Independent reviewer required')
 with db:
  db.execute('INSERT INTO review_events(target_type,target_id,fingerprint,dimension,decision,reviewer,evidence,created_at) VALUES(?,?,?,?,?,?,?,?)',(target_type,target_id,row[0],dimension,decision,reviewer.strip(),evidence.strip(),datetime.datetime.now(datetime.timezone.utc).isoformat()))

def main():
 p=argparse.ArgumentParser();p.add_argument('--db',type=pathlib.Path,default=ROOT/'output/content.sqlite');sub=p.add_subparsers(dest='cmd',required=True)
 r=sub.add_parser('decide');r.add_argument('target_type',choices=['raw','draft']);r.add_argument('target_id');r.add_argument('dimension',choices=['rights','pedagogy']);r.add_argument('decision',choices=['approved','rejected']);r.add_argument('--reviewer',required=True);r.add_argument('--evidence',required=True)
 sub.add_parser('summary');a=p.parse_args()
 with sqlite3.connect(a.db) as db:
  if a.cmd=='decide': decide(db,a.target_type,a.target_id,a.dimension,a.decision,a.reviewer,a.evidence)
  print(json.dumps({k:db.execute('SELECT count(*) FROM '+k).fetchone()[0] for k in ('review_events','reviewed_content','reviewed_drafts')},indent=2))
if __name__=='__main__':main()
