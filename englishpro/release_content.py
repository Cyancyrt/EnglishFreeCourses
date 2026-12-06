"""Targeted Phase 8 corrections. Preserve archives and user-authored revisions."""
import json,time
from .core import ROOT
from .learning import validate

IDS=('p7-0617','p7-0622','p7-0627','p7-0632')

def apply(db):
    source={i['id']:i for i in json.loads((ROOT/'data/phase7_items.json').read_text(encoding='utf8')) if i['id'] in IDS}
    changed=[]
    for ident in IDS:
        row=db.execute('SELECT payload_json,origin,kind,skill,exam_scope FROM draft_items WHERE id=?',(ident,)).fetchone()
        if not row or row[1]!='original Phase 7 template-assisted mock draft; not scraped':continue
        p=json.loads(row[0]);original=source[ident]['payload']
        if p!=original:continue
        p['options']=[('cooperatively' if x=='cooperating' else x) for x in p['options']]
        p['explanation']='Cooperation is the noun expressing joint effort. The other options are a verb, adjective or adverb and do not fit after your in this sentence.'
        validate(row[2],row[3],row[4],p,db)
        origin='original Phase 7 mock draft; Phase 8 distractor correction; not scraped'
        db.execute('UPDATE draft_items SET payload_json=?,origin=?,status=\'pending\' WHERE id=?',(json.dumps(p,ensure_ascii=False),origin,ident))
        snapshot=dict(id=ident,kind=row[2],skill=row[3],exam_scope=row[4],payload=p)
        db.execute('INSERT INTO author_revisions(item_id,action,snapshot,actor,at) VALUES(?,?,?,?,?)',(ident,'edit',json.dumps(snapshot,ensure_ascii=False),'phase8-content-audit',int(time.time())))
        changed.append(ident)
    return changed
