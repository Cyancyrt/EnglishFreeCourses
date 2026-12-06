"""Import specifically cleared local text/WAV items from mixed-rights sources.
Operator supplies evidence; this is not automatic legal clearance. No network or HTML scraping.
"""
import argparse, json, pathlib, sqlite3, hashlib, re, urllib.parse, shutil, wave
import collect
ROOT=collect.ROOT
LICENSES={'CC0-1.0','CC-BY-4.0','CC-BY-3.0','CC-BY-SA-4.0','Public-Domain'}

def import_items(db, manifest, media_root=ROOT/'data/imported_media'):
 sources={s['id']:s for s in json.loads((ROOT/'sources.json').read_text()) if s['mode']=='manual_review'}
 records=json.loads(manifest.read_text(encoding='utf-8'));prepared=[];seen=set()
 if not isinstance(records,list) or not records:raise ValueError('Nonempty list required')
 for item in records:
  required=('source_id','item_id','kind','license','source_url','rights_evidence_url','attribution','title','text')
  if any(not isinstance(item.get(k),str) or not item[k].strip() for k in required):raise ValueError('Missing source metadata')
  source=sources.get(item['source_id']);kind=item['kind'];license=item['license'];key=item['item_id']
  if not source or kind not in ('lesson','passage','transcript') or license not in LICENSES or not re.fullmatch(r'[a-zA-Z0-9_-]{1,100}',key):raise ValueError('Unregistered source, restricted license, or invalid item')
  if any(urllib.parse.urlsplit(item[k]).scheme!='https' or not urllib.parse.urlsplit(item[k]).hostname for k in ('source_url','rights_evidence_url')):raise ValueError('HTTPS source and rights evidence required')
  identity=source['id']+':'+key
  if identity in seen:raise ValueError('Duplicate item ID')
  seen.add(identity)
  payload={k:item[k] for k in ('title','text','rights_evidence_url')};payload.update(skill=item.get('skill'),license_review='pending',origin='operator-supplied manifest; not verified remotely')
  media=None
  if kind=='transcript':
   if not isinstance(item.get('audio_file'),str) or not item.get('audio_license') in LICENSES or not item.get('audio_attribution') or not item.get('audio_rights_evidence_url','').startswith('https://'):raise ValueError('Audio needs separate rights metadata')
   path=(manifest.parent/item['audio_file']).resolve()
   if not path.is_relative_to(manifest.parent.resolve()) or path.suffix.lower()!='.wav' or path.stat().st_size>50*1024*1024:raise ValueError('Audio path or size invalid')
   with wave.open(str(path)) as f:
    if not f.getnframes():raise ValueError('Empty WAV')
   h=collect.digest(path);dest=media_root/(h+'.wav');media=(path,dest)
   payload.update(audio_path=dest.relative_to(ROOT).as_posix() if dest.is_relative_to(ROOT) else str(dest),audio_sha256=h,audio_license=item['audio_license'],audio_attribution=item['audio_attribution'],audio_rights_evidence_url=item['audio_rights_evidence_url'])
  s={**source,'kind':kind,'license':license,'notes':item['attribution']+' | rights evidence: '+item['rights_evidence_url']}
  prepared.append((collect.make_row(s,key,payload,item['source_url']),media))
 collect.setup(db)
 with db:
  for record,media in prepared:
   if media:
    path,dest=media;dest.parent.mkdir(parents=True,exist_ok=True)
    if not dest.exists():shutil.copyfile(path,dest)
    if collect.digest(dest)!=json.loads(record[-2])['audio_sha256']:raise ValueError('Media checksum mismatch')
   db.execute('''INSERT INTO content VALUES (?,?,?,?,?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET kind=excluded.kind,source_url=excluded.source_url,license=excluded.license,attribution=excluded.attribution,status=excluded.status,payload_json=excluded.payload_json,sha256=excluded.sha256''',record)
 return len(prepared)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('manifest',type=pathlib.Path);p.add_argument('--db',type=pathlib.Path,default=ROOT/'output/content.sqlite');a=p.parse_args()
 with sqlite3.connect(a.db) as db: print('Imported pending items:',import_items(db,a.manifest.resolve()))
 print('Run python port_data.py, then review individual items.')
