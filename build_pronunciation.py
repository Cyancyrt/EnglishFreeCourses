"""Build offline synthetic pronunciation audio for starter words and curated notes."""
import argparse,csv,hashlib,json,os,shutil,subprocess,tempfile,wave
from pathlib import Path
from englishpro.vocab_guide import GUIDES
from englishpro.core import ROOT


def verify_wav(path):
    with wave.open(str(path),'rb') as f:
        if f.getnframes()==0 or f.getframerate()<8000:raise ValueError('Invalid audio '+str(path))


def build(root=ROOT,engine='auto'):
    root=Path(root)
    if engine=='auto':engine='sapi' if os.name=='nt' else 'espeak'
    with (root/'data/starter_words.csv').open(encoding='utf8') as f:words={r['word'].casefold() for r in csv.DictReader(f)}
    words.update(GUIDES)
    dest=root/'data/pronunciation_audio';dest.mkdir(exist_ok=True)
    old_manifest=dest/'manifest.json'
    old=json.loads(old_manifest.read_text(encoding='utf8')) if old_manifest.exists() else {}
    manifest={};jobs=[];voices={}
    with tempfile.TemporaryDirectory(prefix='.speech-',dir=dest) as folder:
        stage=Path(folder)
        for w in sorted(words):
            ident=hashlib.sha256(w.encode()).hexdigest();path=dest/(ident+'.wav')
            if path.exists():
                try:
                    verify_wav(path)
                    record=old.get('words',{}).get(w,{})
                    if record.get('sha256') and hashlib.sha256(path.read_bytes()).hexdigest()==record['sha256']:
                        voices[w]=record.get('voice',old.get('origin','existing synthetic WAV'));continue
                except (OSError,EOFError,wave.Error,ValueError):pass
            jobs.append(dict(id=w,path=str(stage/path.name),text=w,voice='en-US'))
        if jobs and engine=='sapi':
            exe=shutil.which('powershell.exe')
            if not exe:raise RuntimeError('Windows PowerShell with an English desktop voice is required.')
            request=stage/'jobs.json';result=stage/'voices.json'
            request.write_text(json.dumps(jobs,ensure_ascii=False),encoding='utf8')
            subprocess.run([exe,'-NoProfile','-NonInteractive','-File',str(root/'synthesize_windows.ps1'),str(request),str(result)],check=True)
            voices.update(json.loads(result.read_text(encoding='utf-8-sig')))
        elif jobs:
            exe=shutil.which('espeak') or shutil.which('espeak.exe')
            if not exe:raise RuntimeError('Install eSpeak or use Windows SAPI.')
            for j in jobs:
                subprocess.run([exe,'-v','en-us','-s','145','-w',j['path'],'--stdin'],input=(j['text']+'\n').encode('utf8'),check=True,timeout=15)
                voices[j['id']]='eSpeak en-us'
        for j in jobs:verify_wav(Path(j['path']))
        for j in jobs:
            path=Path(j['path']);path.replace(dest/path.name)
        for w in sorted(words):
            path=dest/(hashlib.sha256(w.encode()).hexdigest()+'.wav');verify_wav(path)
            manifest[w]={'file':path.name,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'voice':voices[w]}
        temp=stage/'manifest.json';temp.write_text(json.dumps({'origin':'Synthetic offline speech; default reading, may not match each homograph sense','words':manifest},ensure_ascii=False),encoding='utf8');temp.replace(old_manifest)
    print(f'{len(manifest)} offline pronunciation files verified.')
    return manifest
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--engine',choices=['auto','espeak','sapi'],default='auto');build(engine=p.parse_args().engine)
