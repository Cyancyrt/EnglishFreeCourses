"""Restore the complete local-preview application from the small, offline source archive.
Fresh install only: never replace existing data or an installed database.
"""
import argparse, csv, hashlib, json, os, re, shutil, sqlite3, subprocess, sys, tarfile, tempfile, wave
from collections import defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parent
SEEDS=('draft_items.json','phase3_items.json','phase4_items.json','phase5_items.json','phase6_items.json','phase7_items.json')

def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1048576),b''):h.update(block)
    return h.hexdigest()

def unpack(stage):
    archive=ROOT/'learning_sources.tar.xz'
    manifest=json.loads((ROOT/'learning_sources_manifest.json').read_text(encoding='utf-8'))
    if sha(archive)!=manifest['archive_sha256']:raise ValueError('Source archive checksum mismatch')
    expected=manifest['files'];seen=set();total=0
    with tarfile.open(archive,'r:xz') as tar:
        for m in tar:
            name=m.name
            if not m.isfile() or name not in expected or name in seen or not name.startswith('data/') or '\\' in name or '..' in name.split('/') or ':' in name:raise ValueError('Unexpected archive member '+name)
            total+=m.size
            if total>30*1024*1024:raise ValueError('Source archive too large')
            dest=stage/name;dest.parent.mkdir(parents=True,exist_ok=True)
            with tar.extractfile(m) as f, dest.open('wb') as out:shutil.copyfileobj(f,out)
            if sha(dest)!=expected[name]:raise ValueError('Source file checksum mismatch: '+name)
            seen.add(name)
    if seen!=set(expected):raise ValueError('Missing source archive members')
    # Recreate the original CSV exactly from the bundled, unchanged CMU dictionary.
    # This removes a redundant copy of the same linguistic data from the ZIP.
    entries=defaultdict(list)
    with (stage/'data/cmudict.dict').open(encoding='utf8') as f:
        for line in f:
            parts=line.strip().split('#')[0].split()
            if not parts:raise ValueError('Invalid CMU dictionary entry')
            entries[re.sub(r'\(\d+\)$','',parts[0])].append(parts[1:])
    if len(entries)!=126052 or sum(map(len,entries.values()))!=135166:raise ValueError('Unexpected CMU dictionary count')
    dest=stage/'data/pronunciation.csv'
    with dest.open('w',encoding='utf8',newline='') as f:
        writer=csv.writer(f);writer.writerow(['word','variant','arpabet','syllables','source_id','license'])
        for word,variants in sorted(entries.items()):
            for index,phones in enumerate(variants,1):writer.writerow([word,index,' '.join(phones),sum(x[-1:].isdigit() for x in phones),'cmudict','LicenseRef-CMUdict'])
    if sha(dest)!=manifest['generated_pronunciation_csv_sha256']:raise ValueError('Reconstructed pronunciation CSV checksum mismatch')

def audio_build(engine):
    allitems={name:json.loads((ROOT/'data'/name).read_text(encoding='utf8')) for name in SEEDS}
    jobs=[];records={};(ROOT/'data/audio').mkdir(exist_ok=True)
    for name,items in allitems.items():
        for i in items:
            if i['kind']!='transcript':continue
            p=i['payload'];rel=p['audio_path'];dest=(ROOT/rel).resolve()
            if not dest.is_relative_to(ROOT/'data/audio') or dest.suffix!='.wav' or rel in records:raise ValueError('Invalid audio path: '+rel)
            jobs.append(dict(path=str(dest),text=p['text'],voice=p['audio_voice'],speed=150 if name=='phase7_items.json' else 145,stdin=name=='draft_items.json',id=rel))
            records[rel]=(p,p['audio_sha256'])
    if len(jobs)!=178:raise ValueError('Expected 178 audio files')
    voices={}
    if engine=='auto':engine='sapi' if os.name=='nt' else 'espeak'
    if engine=='sapi':
        exe=shutil.which('powershell.exe')
        if not exe:raise RuntimeError('Windows PowerShell is required for built-in offline speech synthesis')
        request=ROOT/'audio_jobs.json';result=ROOT/'audio_voices.json'
        request.write_text(json.dumps(jobs,ensure_ascii=False),encoding='utf-8')
        subprocess.run([exe,'-NoProfile','-NonInteractive','-File',str(ROOT/'synthesize_windows.ps1'),str(request),str(result)],check=True)
        voices=json.loads(result.read_text(encoding='utf-8-sig'));request.unlink();result.unlink()
    else:
        exe=shutil.which('espeak') or shutil.which('espeak.exe')
        if not exe:raise RuntimeError('Install eSpeak (or choose Windows SAPI on Windows) before building audio')
        for j in jobs:
            cmd=[exe,'-v',j['voice'],'-s',str(j['speed']),'-w',j['path']]
            if j['stdin']:subprocess.run(cmd+['--stdin'],input=j['text'].encode('utf-8'),check=True)
            else:subprocess.run(cmd+[j['text']],check=True)
            voices[j['id']]=j['voice']
    identical=0;duration=0;changes=[]
    for j in jobs:
        rel=j['id'];p,old=records[rel];path=ROOT/rel
        with wave.open(str(path),'rb') as w:
            if w.getnframes()<=0 or w.getframerate()<=0:raise ValueError('Empty or invalid WAV '+rel)
            duration+=w.getnframes()/w.getframerate()
        new=sha(path)
        if new==old:identical+=1;continue
        p['audio_sha256']=new;p['audio_origin']='Original synthetic '+('Windows SAPI' if engine=='sapi' else 'eSpeak')+' audio; locally regenerated from bundled transcript';p['audio_voice']=voices[rel];p['media_review']='pending'
        changes.append(dict(path=rel,original_sha256=old,local_sha256=new,voice=voices[rel]))
    if changes:
        for name,items in allitems.items():
            if any(i['kind']=='transcript' and i['payload']['audio_path'] in {c['path'] for c in changes} for i in items):
                (ROOT/'data'/name).write_text(json.dumps(items,ensure_ascii=False,indent=2),encoding='utf8')
    print(f'Audio: {len(jobs)} generated, {identical} byte-identical to original; engine {engine}.',flush=True)
    return dict(engine=engine,files=len(jobs),byte_identical=identical,duration_seconds=round(duration,2),regenerated_media=changes)

def build(engine):
    from contextlib import closing
    import collect,port_data,export_app
    from englishpro.learning import install_seed
    from englishpro.toefl_seed import install as tf
    from englishpro.ielts_seed import install as ie
    from englishpro.toeic_seed import install as tc
    from englishpro.mock_seed import install as mock
    print('Generating listening audio from original transcripts...',flush=True)
    audio=audio_build(engine)
    out=ROOT/'output';out.mkdir(exist_ok=True)
    print('Rebuilding linguistic database and application content...',flush=True)
    with closing(sqlite3.connect(out/'content.sqlite')) as db:
        collect.setup(db);report=[]
        for source in json.loads((ROOT/'sources.json').read_text(encoding='utf8')):
            if source['mode']!='local':continue
            path=ROOT/source.get('local_file','data/pronunciation.csv');source['_origin']='bundled_local'
            parsed,stored=collect.ingest(db,source,path);report.append(dict(source_id=source['id'],parsed=parsed,stored=stored,sha256=sha(path),status='imported',origin='bundled_local'))
            print(f"  {source['id']}: {stored:,} records",flush=True)
        db.commit();port_data.rebuild(db)
        with db:
            db.execute('BEGIN IMMEDIATE');install_seed(db);tf(db);ie(db);tc(db);mock(db)
        quality=port_data.audit(db)
        preview=export_app.export(db,out/'preview',True);approved=export_app.export(db,out/'approved',False)
        expected={'cmudict':135166,'textblob_pos':94118}
        if quality['staging_by_source']!=expected or quality['catalog_rows']!=229284 or quality['starter_words']!=1000 or sum(quality['draft_counts'].values())!=1445 or quality['integrity']!='ok' or quality['foreign_key_violations']!=0 or preview['private_answers']!=999 or approved['items']!=0 or preview['private_transcripts']!=178:raise ValueError('Rebuilt database failed acceptance checks')
    for name,obj in [('quality_report.json',quality),('compact_restore_report.json',dict(audio=audio,imports=report,quality=quality,preview=preview,approved=approved))]:
        (out/name).write_text(json.dumps(obj,indent=2,ensure_ascii=False),encoding='utf8')
    print('Database and audio verified; content ready.',flush=True)

def restore(engine):
    db=ROOT/'output/content.sqlite';data=ROOT/'data'
    if db.is_file() and data.is_dir():
        print('Existing installation found; leaving all data unchanged.');return
    if db.exists() or data.exists() or (ROOT/'runtime/app.sqlite').exists():raise RuntimeError('Incomplete or existing installation detected. Extract the original compact ZIP into a NEW folder. No data was overwritten.')
    if shutil.disk_usage(ROOT).free<1024**3:raise RuntimeError('At least 1 GiB free disk space is required to rebuild the local application.')
    lock=ROOT/'.compact_install.lock'
    try:fd=os.open(lock,os.O_CREAT|os.O_EXCL|os.O_WRONLY)
    except FileExistsError:raise RuntimeError('Another installation is running or was interrupted. Use a fresh extraction folder.')
    os.close(fd);published=[]
    try:
        with tempfile.TemporaryDirectory(prefix='.compact-build-',dir=ROOT) as t:
            stage=Path(t);unpack(stage)
            for p in ROOT.glob('*.py'):shutil.copy2(p,stage/p.name)
            for name in ('sources.json','synthesize_windows.ps1'):shutil.copy2(ROOT/name,stage/name)
            shutil.copytree(ROOT/'englishpro',stage/'englishpro',ignore=shutil.ignore_patterns('__pycache__'))
            subprocess.run([sys.executable,str(stage/'compact_restore.py'),'--internal-build','--engine',engine],check=True,cwd=stage)
            out=ROOT/'output';out.mkdir(exist_ok=True)
            targets=[(stage/'data',data),(stage/'output/preview',out/'preview'),(stage/'output/approved',out/'approved'),(stage/'output/compact_restore_report.json',out/'compact_restore_report.json'),(stage/'output/quality_report.json',out/'quality_report_compact.json'),(stage/'output/content.sqlite',db)]
            if any(b.exists() for a,b in targets):raise RuntimeError('Unexpected existing destination; no overwrite permitted')
            for a,b in targets:a.rename(b);published.append(b)
    except BaseException:
        for p in reversed(published):
            if p.is_dir():shutil.rmtree(p)
            else:p.unlink(missing_ok=True)
        raise
    finally:lock.unlink(missing_ok=True)
    print('Installation complete. Run run_app.bat (Windows) or python run_app.py --preview.',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--engine',choices=['auto','espeak','sapi'],default='auto');p.add_argument('--internal-build',action='store_true',help=argparse.SUPPRESS);args=p.parse_args()
    try:
        if args.internal_build:build(args.engine)
        else:restore(args.engine)
    except Exception as e:print('Installation failed:',e,file=sys.stderr);sys.exit(1)
