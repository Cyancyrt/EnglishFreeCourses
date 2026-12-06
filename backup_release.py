"""Offline operator backup and verified recovery to a NEW directory.
Stop app and collectors before use. Backups contain passwords (hashes), answers and personal data.
"""
import argparse, hashlib, json, os, shutil, sqlite3, tempfile
from contextlib import closing
from pathlib import Path
from englishpro.core import ROOT

REQUIRED={'output/content.sqlite','runtime/app.sqlite','sources.json'}

def digest(path):
    with path.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()

def check_db(path):
    with closing(sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True)) as db:
        if db.execute('PRAGMA integrity_check').fetchall()!=[('ok',)] or db.execute('PRAGMA foreign_key_check').fetchone():
            raise ValueError(f'Database integrity failure: {path.name}')

def snapshot(src,dest):
    if not src.is_file() or src.is_symlink(): raise ValueError(f'Missing or linked database: {src}')
    dest.parent.mkdir(parents=True,exist_ok=True)
    with closing(sqlite3.connect(src.resolve().as_uri()+'?mode=ro',uri=True)) as origin, closing(sqlite3.connect(dest)) as target:
        origin.backup(target)
        target.commit();target.execute('PRAGMA journal_mode=DELETE')
    check_db(dest)

def safe_relative(name):
    p=Path(name)
    if p.is_absolute() or '\\' in name or ':' in name or any(x in ('..','.') for x in p.parts) or p.as_posix()!=name:
        raise ValueError('Invalid manifest path')
    if name not in REQUIRED and not (name.startswith('data/') or name.startswith('licenses/') or name.startswith('output/raw/')):raise ValueError('Unexpected backup path')
    return p

def files_under(root):
    for folder in ('data','licenses','output/raw'):
        for p in sorted((root/folder).rglob('*')):
            if p.is_symlink():raise ValueError(f'Linked file not supported: {p}')
            if p.is_file():yield p
    yield root/'sources.json'

def stage(destination):
    destination=destination.resolve()
    if destination.exists():raise ValueError('Destination already exists; never overwrite')
    destination.parent.mkdir(parents=True,exist_ok=True)
    return destination,Path(tempfile.mkdtemp(prefix='.englishpro-',dir=destination.parent))

def make_backup(root,destination):
    root=Path(root).resolve();destination=Path(destination).resolve()
    if destination.is_relative_to(root):raise ValueError('Store backup outside application directory')
    destination,tmp=stage(destination)
    try:
        for name in sorted(REQUIRED-{'sources.json'}):snapshot(root/name,tmp/name)
        for src in files_under(root):
            if not src.is_file() or src.is_symlink():raise ValueError(f'Missing or linked file: {src}')
            rel=src.relative_to(root);dest=tmp/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dest)
        manifest={p.relative_to(tmp).as_posix():{'size':p.stat().st_size,'sha256':digest(p)} for p in tmp.rglob('*') if p.is_file()}
        (tmp/'backup_manifest.json').write_text(json.dumps({'format':1,'files':manifest},indent=2),encoding='utf8')
        verify_backup(tmp);tmp.rename(destination);return len(manifest)
    finally:
        if tmp.exists():shutil.rmtree(tmp)

def verify_backup(root):
    root=Path(root).resolve();m=json.loads((root/'backup_manifest.json').read_text(encoding='utf8'))
    if m.get('format')!=1 or not isinstance(m.get('files'),dict) or not REQUIRED<=set(m['files']):raise ValueError('Incomplete backup manifest')
    for name,meta in m['files'].items():
        p=root/safe_relative(name)
        if not p.resolve().is_relative_to(root) or any(q.is_symlink() for q in (p,*p.parents) if q!=root and q.is_relative_to(root)) or not p.is_file() or p.stat().st_size!=meta['size'] or digest(p)!=meta['sha256']:raise ValueError(f'Backup checksum mismatch: {name}')
        if name.endswith('.sqlite'):check_db(p)
    return m

def recover(source,destination):
    source=Path(source).resolve();destination=Path(destination).resolve()
    if destination.is_relative_to(source):raise ValueError('Recover outside the backup directory')
    m=verify_backup(source);destination,tmp=stage(destination)
    try:
        for name in m['files']:
            p=tmp/safe_relative(name);p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source/name,p)
            if digest(p)!=m['files'][name]['sha256']:raise ValueError('Copy changed during recovery')
        # Never restore old active credentials; users sign in again.
        with closing(sqlite3.connect(tmp/'runtime/app.sqlite')) as db, db:
            db.execute('DELETE FROM sessions');db.execute('DELETE FROM auth_limits')
        check_db(tmp/'runtime/app.sqlite');tmp.rename(destination)
    finally:
        if tmp.exists():shutil.rmtree(tmp)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=ROOT);sub=p.add_subparsers(dest='command',required=True)
    b=sub.add_parser('backup');b.add_argument('destination',type=Path)
    v=sub.add_parser('verify');v.add_argument('source',type=Path)
    r=sub.add_parser('recover');r.add_argument('source',type=Path);r.add_argument('destination',type=Path)
    a=p.parse_args()
    try:
        if a.command=='backup':print(f'Backup verified: {make_backup(a.root,a.destination)} files. Keep private.')
        elif a.command=='verify':print(f"Verified {len(verify_backup(a.source)['files'])} files.")
        else:recover(a.source,a.destination);print('Recovery data verified in new directory. See RELEASE_GUIDE.md; sign in again.')
    except (OSError,ValueError,sqlite3.Error,KeyError,TypeError) as e:p.error(str(e))
if __name__=='__main__':main()
