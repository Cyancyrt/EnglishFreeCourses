"""Stop app and back up both databases first. Install bundled seeds, apply Phase 8 content corrections and migrate account DB."""
import argparse
from pathlib import Path
from englishpro.core import ROOT,connect,migrate
from englishpro.learning import install_seed
from englishpro.toefl_seed import install as install_toefl
from englishpro.ielts_seed import install as install_ielts
from englishpro.toeic_seed import install as install_toeic
from englishpro.mock_seed import install
import governance

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--content-db',type=Path,default=ROOT/'output/content.sqlite');p.add_argument('--app-db',type=Path,default=ROOT/'runtime/app.sqlite');a=p.parse_args()
    if not a.content_db.is_file():p.error('Missing content DB; rebuild Phase 1 first.')
    with connect(a.content_db) as db:
        db.execute('BEGIN IMMEDIATE');governance.setup(db);install_seed(db);install_toefl(db);install_ielts(db);install_toeic(db);install(db)
        print('Mock seed rows (Phase 8 corrections applied where unmodified):',db.execute("SELECT count(*) FROM draft_items WHERE id LIKE 'p7-%'").fetchone()[0])
    if a.app_db.exists():migrate(a.app_db);print('Account DB schema v6 ready.')
if __name__=='__main__':main()
