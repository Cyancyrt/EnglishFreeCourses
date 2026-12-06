"""Rebuild full EnglishPro website locally; no existing account data is replaced."""
import argparse,hashlib,json,sqlite3,subprocess,sys
from pathlib import Path
from build_dictionary import EXPECTED_SHA256,download,build as build_dictionary
from build_pronunciation import build as build_pronunciation
ROOT=Path(__file__).resolve().parent

def dictionary_status(db):
    with sqlite3.connect(db) as conn:
        if not conn.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='ep_dict_meta'").fetchone():return {}
        return dict(conn.execute('SELECT key,value FROM ep_dict_meta'))

def main():
    p=argparse.ArgumentParser(description=__doc__);g=p.add_mutually_exclusive_group();g.add_argument('--local-index',action='store_true',help='Explicit limited preview without WordNet definitions');g.add_argument('--xml',type=Path,help='Verified official 2025 XML.gz');p.add_argument('--engine',choices=['auto','espeak','sapi'],default='auto');a=p.parse_args()
    subprocess.run([sys.executable,str(ROOT/'compact_restore.py'),'--engine',a.engine],cwd=ROOT,check=True)
    db=ROOT/'output/content.sqlite';meta=dictionary_status(db)
    build_pronunciation(ROOT,a.engine)
    if meta.get('status')=='wordnet_imported' and int(meta.get('defined_words',0))>=100000 and meta.get('xml_sha256')==EXPECTED_SHA256:
        print('Existing verified full dictionary retained.');status=meta
    elif a.local_index:
        if meta.get('status')=='wordnet_imported':raise RuntimeError('Refusing to replace an existing full dictionary with a local-only index.')
        status=meta if meta.get('status')=='local_forms_only' and int(meta.get('words',0))>=100000 else build_dictionary(db)
    else:
        xml=a.xml or download(ROOT/'output/raw/english-wordnet-2025.xml.gz')
        if hashlib.sha256(xml.read_bytes()).hexdigest()!=EXPECTED_SHA256:raise ValueError('Official WordNet checksum mismatch')
        status=build_dictionary(db,xml)
    print(json.dumps(status,indent=2));print('Website setup complete. '+('LIMITED dictionary preview (local forms only).' if status.get('status')=='local_forms_only' else 'Full dictionary validation passed.'))
if __name__=='__main__':main()
