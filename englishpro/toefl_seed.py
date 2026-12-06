"""Idempotent install of bundled original TOEFL drafts; no network or TTS required."""
import json
from .core import ROOT
from .learning import validate,setup_content
def install(db):
    setup_content(db)
    data=json.loads((ROOT/'data/phase4_items.json').read_text(encoding='utf8'))
    for i in data:
        if db.execute('SELECT 1 FROM author_revisions WHERE item_id=?',(i['id'],)).fetchone():continue
        if i['kind'] in ('exercise','lesson'):validate(i['kind'],i['skill'],'TOEFL',i['payload'],db)
        db.execute('INSERT INTO draft_items VALUES(?,?,?,?,?,?,?)',(i['id'],i['kind'],i['skill'],'TOEFL',json.dumps(i['payload'],ensure_ascii=False),'pending','original Phase 4 AI-authored draft; not scraped'))
        db.execute('INSERT INTO author_revisions(item_id,action,snapshot,actor,at) VALUES(?,?,?,?,?)',(i['id'],'seed',json.dumps(i,ensure_ascii=False),'seed',0))
