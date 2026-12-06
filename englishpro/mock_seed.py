"""Idempotent Phase 7 seed install; preserve author revisions and archives."""
import json
from .core import ROOT
from .learning import setup_content,validate

def install(db):
    setup_content(db)
    for i in json.loads((ROOT/'data/phase7_items.json').read_text(encoding='utf8')):
        if db.execute('SELECT 1 FROM author_revisions WHERE item_id=?',(i['id'],)).fetchone():continue
        if i['kind'] in ('exercise','lesson'):validate(i['kind'],i['skill'],i['exam_scope'],i['payload'],db)
        db.execute('INSERT INTO draft_items VALUES(?,?,?,?,?,?,?)',(i['id'],i['kind'],i['skill'],i['exam_scope'],json.dumps(i['payload'],ensure_ascii=False),'pending','original Phase 7 template-assisted mock draft; not scraped'))
        db.execute('INSERT INTO author_revisions(item_id,action,snapshot,actor,at) VALUES(?,?,?,?,?)',(i['id'],'seed',json.dumps(i,ensure_ascii=False),'seed',0))
    from .release_content import apply
    apply(db)
