"""Upgrade an existing Phase 2 content DB in place. Stop app and back up first."""
import argparse
from pathlib import Path
from englishpro.core import ROOT,connect,migrate
from englishpro.learning import install_seed
import governance

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--content-db',type=Path,default=ROOT/'output/content.sqlite');p.add_argument('--app-db',type=Path,default=ROOT/'runtime/app.sqlite');a=p.parse_args()
    if not a.content_db.is_file():p.error('Content database missing. Rebuild Phase 1 first.')
    with connect(a.content_db) as db:
        db.execute('BEGIN IMMEDIATE');governance.setup(db);install_seed(db)
        print('Phase 3 content objects:',db.execute("SELECT count(*) FROM draft_items WHERE id LIKE 'p3-%'").fetchone()[0])
    if a.app_db.exists():migrate(a.app_db);print('Account database migrated to schema v2.')
if __name__=='__main__':main()
