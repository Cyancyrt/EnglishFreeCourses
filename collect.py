"""Official export acquisition, with explicit source allowlist. Python 3.10+ standard library."""
import argparse, bz2, csv, gzip, hashlib, json, pathlib, sqlite3, time, urllib.error, urllib.request, urllib.parse, urllib.robotparser, xml.etree.ElementTree as ET
from datetime import datetime,timezone
ROOT=pathlib.Path(__file__).resolve().parent
UA='EnglishProOpenData/0.1 (educational data importer)'
MAX_BYTES=250*1024*1024
MAX_EXPANDED=1024*1024*1024
MAX_ROWS=3_000_000

def now(): return datetime.now(timezone.utc).isoformat()
def digest(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def robots_ok(url):
 u=urllib.parse.urlsplit(url); base=f'{u.scheme}://{u.netloc}'
 req=urllib.request.Request(base+'/robots.txt',headers={'User-Agent':UA})
 try:
  with urllib.request.build_opener(NoRedirect()).open(req,timeout=12) as res:
   data=res.read(1024*1024+1)
   if len(data)>1024*1024: raise ValueError('robots.txt too large')
   txt=data.decode('utf-8','replace')
 except urllib.error.HTTPError as e:
  if e.code==404: return
  raise
 rp=urllib.robotparser.RobotFileParser();rp.parse(txt.splitlines())
 if not rp.can_fetch(UA,url): raise ValueError('robots.txt disallows access')
 delay=rp.crawl_delay(UA) or rp.crawl_delay('*') or 0
 time.sleep(max(1,delay))
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*args,**kwargs): raise ValueError('Redirect requires manual source review')
def download(source, dest):
 url=source['url'];
 if urllib.parse.urlsplit(url).scheme!='https': raise ValueError('HTTPS required')
 robots_ok(url)
 req=urllib.request.Request(url,headers={'User-Agent':UA})
 temp=dest.with_suffix(dest.suffix+'.part'); size=0
 try:
  with urllib.request.build_opener(NoRedirect()).open(req,timeout=45) as res, temp.open('wb') as f:
   if 'text/html' in res.headers.get('Content-Type','').lower(): raise ValueError('HTML received, not dataset')
   for b in iter(lambda:res.read(1024*1024),b''):
    size+=len(b)
    if size>MAX_BYTES: raise ValueError('Download exceeds 250 MiB limit')
    f.write(b)
  if not size: raise ValueError('Empty file')
  temp.replace(dest)
 finally: temp.unlink(missing_ok=True)
def setup(db):
 db.execute("PRAGMA foreign_keys=ON")
 db.execute('''CREATE TABLE IF NOT EXISTS content(id TEXT PRIMARY KEY, source_id TEXT NOT NULL, kind TEXT NOT NULL, source_url TEXT NOT NULL, license TEXT NOT NULL, attribution TEXT NOT NULL, status TEXT NOT NULL, payload_json TEXT NOT NULL, sha256 TEXT NOT NULL)''')
 db.execute('CREATE INDEX IF NOT EXISTS idx_content_source ON content(source_id,kind)')
 db.execute('CREATE INDEX IF NOT EXISTS idx_content_hash ON content(sha256)')
def make_row(source,key,payload,url=None):
 text=json.dumps(payload,ensure_ascii=False,sort_keys=True,separators=(',',':'))
 h=hashlib.sha256(text.encode()).hexdigest()
 return (source['id']+':'+str(key),source['id'],source['kind'],url or source['landing'],source['license'],source['name']+' | '+source['landing']+' | '+source['notes'],'needs_content_review',text,h)
class BoundedReader:
 def __init__(self, stream, xml=False): self.stream=stream; self.total=0; self.xml=xml; self.tail=b''
 def read(self, n=-1):
  n=65536 if n<0 else min(n,65536)
  data=self.stream.read(n); self.total+=len(data)
  if self.total>MAX_EXPANDED: raise ValueError('Expanded data exceeds limit')
  if self.xml:
   block=(self.tail+data).upper()
   if b'<!ENTITY' in block: raise ValueError('XML entity declarations prohibited')
   self.tail=block[-16:]
  return data

def records(source,path):
 kind=source['kind']
 if kind=='pos_lexicon':
  with path.open(encoding="utf-8") as f:
   for line in f:
    if line.startswith(";;;") or not line.strip(): continue
    word,tag=line.rstrip("\n").rsplit(None,1)
    if not word or not tag: raise ValueError("Invalid POS record")
    yield make_row(source,hashlib.sha256((word+"\0"+tag).encode()).hexdigest(),{"word":word,"pos_tag":tag})
 elif kind=='sentence':
  with bz2.open(path,'rt',encoding='utf-8',newline='') as f:
   total=0
   for row in csv.reader(f,delimiter='\t'):
    total+=sum(len(x.encode('utf-8')) for x in row)
    if total>MAX_EXPANDED: raise ValueError('Expanded data exceeds limit')
    if len(row)!=3 or not row[0].isdigit() or row[1]!='eng' or not row[2].strip(): raise ValueError('Invalid Tatoeba record')
    yield make_row(source,row[0],{'text':row[2],'language':'en'},'https://tatoeba.org/en/sentences/show/'+row[0])
 elif kind=='lexical':
  with gzip.open(path,'rb') as f:
   stack=[]
   for event,el in ET.iterparse(BoundedReader(f,xml=True),events=('start','end')):
    if event=='start': stack.append(el); continue
    tag=el.tag.split('}')[-1]
    if tag in ('LexicalEntry','Synset'):
     key=el.get('id')
     if not key: raise ValueError('WordNet record missing id')
     yield make_row(source,tag+':'+key,{'record_type':tag,'lmf_xml':ET.tostring(el,encoding='unicode')})
     if len(stack)>1: stack[-2].remove(el)
     el.clear()
    stack.pop()
 else:
  with path.open(encoding='utf-8-sig',newline='') as f:
   reader=csv.DictReader(f)
   if not reader.fieldnames or len(reader.fieldnames)<2 or len(set(reader.fieldnames))!=len(reader.fieldnames): raise ValueError('Invalid CSV headers')
   if not set(source.get("required_columns",[])).issubset(reader.fieldnames): raise ValueError("Missing expected dataset columns")
   for i,row in enumerate(reader,1):
    if None in row or any(v is None for v in row.values()): raise ValueError('Malformed CSV row')
    if not any(v.strip() for v in row.values()): continue
    primary={"collocation":"collocation","idiom":"idiom","phrasal_verb":"phrasal_verb","confused_word":"word","verb_form":"verb","vocabulary":"word"}.get(kind)
    if source.get("required_columns") and primary and not row[primary].strip(): raise ValueError("Blank key field")
    key=f'{row["word"]}:{row["variant"]}' if kind=='pronunciation' else hashlib.sha256(json.dumps(row,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
    yield make_row(source,key,row)
def ingest(db,source,path):
 if path.stat().st_size>MAX_BYTES: raise ValueError('File exceeds size limit')
 count=0
 with db:
  db.execute('DROP TABLE IF EXISTS temp.incoming')
  db.execute('CREATE TEMP TABLE incoming AS SELECT * FROM content WHERE 0')
  db.execute('CREATE UNIQUE INDEX temp.incoming_id ON incoming(id)')
  for record in records(source,path):
   count+=1
   if count>MAX_ROWS: raise ValueError('Too many records')
   existing=db.execute('SELECT sha256 FROM incoming WHERE id=?',(record[0],)).fetchone()
   if existing and existing[0]!=record[-1]: raise ValueError('Conflicting duplicate ID: '+record[0])
   db.execute('INSERT OR IGNORE INTO incoming VALUES (?,?,?,?,?,?,?,?,?)',record)
  if not count: raise ValueError('No valid records')
  unique=db.execute('SELECT count(*) FROM incoming').fetchone()[0]
  db.execute('DELETE FROM content WHERE source_id=? AND id NOT IN (SELECT id FROM incoming)',(source['id'],))
  db.execute("""INSERT INTO content SELECT * FROM incoming WHERE 1 ON CONFLICT(id) DO UPDATE SET source_id=excluded.source_id,kind=excluded.kind,source_url=excluded.source_url,license=excluded.license,attribution=excluded.attribution,status=excluded.status,payload_json=excluded.payload_json,sha256=excluded.sha256 WHERE content.sha256!=excluded.sha256 OR content.kind!=excluded.kind OR content.source_url!=excluded.source_url OR content.license!=excluded.license OR content.attribution!=excluded.attribution""")
  db.execute('DROP TABLE incoming')
  db.execute('CREATE TABLE IF NOT EXISTS acquisition_history(id INTEGER PRIMARY KEY,source_id TEXT,sha256 TEXT,bytes INTEGER,rows INTEGER,recorded_at TEXT,origin TEXT)')
  db.execute('INSERT INTO acquisition_history(source_id,sha256,bytes,rows,recorded_at,origin) VALUES(?,?,?,?,?,?)',(source['id'],digest(path),path.stat().st_size,unique,now(),source.get('_origin','local_or_fixture')))
 return count,unique
def main():
 p=argparse.ArgumentParser();p.add_argument('--download',action='store_true',help='Fetch allowlisted official releases');p.add_argument('--source',action='append',help='Only named source IDs');p.add_argument('--refresh',action='store_true');p.add_argument('--import-dir',type=pathlib.Path,help='Import manually downloaded official files by exact filename');p.add_argument('--output',type=pathlib.Path,default=ROOT/'output');a=p.parse_args()
 sources=json.loads((ROOT/'sources.json').read_text()); known={s['id'] for s in sources}
 if a.source and set(a.source)-known:p.error('Unknown source ID')
 out=a.output;raw=out/'raw';raw.mkdir(parents=True,exist_ok=True);snapshots=raw/'snapshots';snapshots.mkdir(exist_ok=True);report=[]
 with sqlite3.connect(out/'content.sqlite') as db:
  setup(db)
  for s in sources:
   pending=None;cache=None
   if a.source and s['id'] not in a.source:continue
   result={'source_id':s['id'],'mode':s['mode'],'license':s['license'],'time':now()}
   try:
    if s['mode']=='local':
     path=ROOT/s.get('local_file','data/pronunciation.csv');s['_origin']='bundled_local'
    elif s['mode']=='download':
     cache=raw/(s['id']+'_'+pathlib.PurePosixPath(urllib.parse.urlsplit(s['url']).path).name);path=cache
     pending=cache.with_name(cache.name+'.incoming')
     if a.import_dir:
      candidate=a.import_dir/pathlib.PurePosixPath(urllib.parse.urlsplit(s['url']).path).name
      if candidate.is_file():
       import shutil
       if candidate.stat().st_size>MAX_BYTES: raise ValueError('Manual file too large')
       shutil.copyfile(candidate,pending);path=pending;s['_origin']='manual_unverified'
     if a.download and path==cache and (a.refresh or not cache.exists()):
      download(s,pending);path=pending;s['_origin']='official_url_download'
     s.setdefault('_origin','cached_unverified')
     if not path.exists():raise FileNotFoundError('Not acquired; run with --download')
    else:
     result['status']=s['mode'];report.append(result);continue
    result['sha256']=digest(path);result['bytes']=path.stat().st_size
    result['parsed'],result['stored']=ingest(db,s,path);result['status']='imported';result['origin']=s['_origin']
    if cache:
     import shutil
     snapshot=snapshots/(s['id']+'_'+result['sha256']+'_'+cache.name)
     if not snapshot.exists():shutil.copyfile(path,snapshot)
     if path==pending:pending.replace(cache)
     result['snapshot']=str(snapshot.relative_to(out))
    if s['expected_rows'] and result['parsed']!=s['expected_rows']:result['warning']='Row count differs from published snapshot; review source version'
   except Exception as e:result.update(status='failed' if a.download else 'unavailable',error=str(e))
   finally:
    if pending:pending.unlink(missing_ok=True)
   report.append(result);print(s['id'],result['status'],result.get('stored',''),flush=True)
  result_path=out/'run_report.json';result_path.write_text(json.dumps(report,indent=2),encoding='utf-8')
  (out/'last_run_status.json').write_text(json.dumps({'failed':sum(r['status'] in ('failed','unavailable') for r in report),'scope':a.source or 'all'},indent=2),encoding='utf-8')
 return int(any(r['status'] in ('failed','unavailable') for r in report))
if __name__=='__main__':raise SystemExit(main())
