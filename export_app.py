"""Phase 2 data contract: export approved data by default; explicit offline draft preview.
Keep private answers/transcripts server-side. Exports are snapshots, regenerate after review/revocation.
"""
import argparse, pathlib, sqlite3, json, hashlib, wave
ROOT=pathlib.Path(__file__).resolve().parent

def checked_audio(p):
 path=(ROOT/p['audio_path']).resolve()
 if not any(path.is_relative_to(ROOT/'data'/d) for d in ('audio','imported_media')) or hashlib.sha256(path.read_bytes()).hexdigest()!=p['audio_sha256']:raise ValueError('Audio integrity failure')
 with wave.open(str(path)) as f:
  if not f.getnframes():raise ValueError('Empty WAV')
 return {'path':p['audio_path'],'sha256':p['audio_sha256'],'origin':p.get('audio_origin','operator import')}

def export(db, directory, preview=False):
 directory.mkdir(parents=True,exist_ok=True)
 public={'schema_version':1,'mode':'draft_preview' if preview else 'approved_only','official_exam':False,'items':[],'vocabulary_candidates':[]}
 private={'schema_version':1,'mode':public['mode'],'answers':{},'transcripts':{}}
 table='draft_items' if preview else 'reviewed_drafts'
 for id,kind,skill,scope,raw in db.execute(f'SELECT id,kind,skill,exam_scope,payload_json FROM {table} ORDER BY id'):
  p=json.loads(raw)
  if kind=='question':private['answers'][id]={k:p.pop(k) for k in ('answer_index','explanation')}
  if kind=='exercise' and 'key' in p:private['answers'][id]={k:p.pop(k) for k in ('key','explanation') if k in p}
  if kind=='transcript':
   if not p.get('audio_path'):raise ValueError('Audio missing')
   private['transcripts'][id]=p.pop('text');p['media']=checked_audio(p)
  public['items'].append(dict(id=id,kind=kind,skill=skill,exam_scope=scope,payload=p,review_status='pending_preview' if preview else 'approved',origin='original draft authoring'))
 if preview:
  public['vocabulary_candidates']=[dict(word=w,topic=t,review_status='pending') for w,t in db.execute('SELECT word,topic FROM starter_words ORDER BY word')]
 else:
  for id,kind,skill,scope,raw,license,attribution,url in db.execute('SELECT id,kind,skill,exam_scope,payload_json,license,attribution,source_url FROM reviewed_content ORDER BY id'):
   p=json.loads(raw)
   if kind=='transcript':private['transcripts'][id]=p.pop('text');p['media']=checked_audio(p)
   public['items'].append(dict(id=id,kind=kind,skill=skill,exam_scope=scope,payload=p,review_status='approved',license=license,attribution=attribution,source_url=url))
 for name,obj in [('learner.json',public),('server_private.json',private)]:
  dest=directory/name;temp=dest.with_suffix('.tmp');temp.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8');temp.replace(dest)
 return {'mode':public['mode'],'items':len(public['items']),'candidate_words':len(public['vocabulary_candidates']),'private_answers':len(private['answers']),'private_transcripts':len(private['transcripts'])}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--db',type=pathlib.Path,default=ROOT/'output/content.sqlite');p.add_argument('--preview',action='store_true');p.add_argument('--out',type=pathlib.Path);a=p.parse_args()
 with sqlite3.connect('file:'+str(a.db.resolve())+'?mode=ro',uri=True) as db:print(json.dumps(export(db,a.out or ROOT/'output'/('preview' if a.preview else 'approved'),a.preview),indent=2))
