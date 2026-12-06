"""Phase 3 learning engine: typed original exercises and revision-aware practice."""
import json,re,uuid,time,unicodedata,hashlib
from pathlib import Path
from fastapi import Request,HTTPException,Query
from pydantic import BaseModel,ConfigDict,Field
from typing import Literal,Any
from .core import connect,audit,ROOT
from .catalog import fingerprint,safe_item
SKILLS=('grammar','vocabulary','reading','listening','writing','speaking')
TYPES=('mcq','cloze','reorder','matching','true_false','short_answer','essay','speaking','multi_select')
PUBLIC=('title','body','stem','exercise_type','options','left','right','tokens','rubric','stimulus_id','unit','level','example','select_count')
def norm(v):return ' '.join(unicodedata.normalize('NFKC',v).casefold().split())
def text(v,limit=8000):return isinstance(v,str) and 0<len(v.strip())<=limit and '\x00' not in v

def validate(kind,skill,scope,p,db=None):
    if kind not in ('lesson','exercise') or skill not in SKILLS or scope not in ('shared','TOEFL','IELTS','TOEIC'):raise ValueError('Invalid kind, skill or track')
    if not isinstance(p,dict) or set(p)-set(PUBLIC+('key','explanation',)):raise ValueError('Unsupported payload field')
    if not text(p.get('title'),160) or not text(p.get('unit'),100):raise ValueError('Title and unit required')
    if p.get('level') not in ('foundation','development','extension'):raise ValueError('Invalid instructional level')
    for field in ('example','body','stem','explanation'):
        if field in p and not text(p[field]):raise ValueError('Invalid '+field)
    if kind=='lesson':
        if not text(p.get('body')) or set(p)-{'title','body','unit','level','example'}:raise ValueError('Invalid lesson fields')
        return
    t=p.get('exercise_type');k=p.get('key');allowed={'title','unit','level','stem','exercise_type','stimulus_id'}
    if t not in TYPES or not text(p.get('stem')):raise ValueError('Type and stem required')
    def strings(v,lo=2,hi=12):return isinstance(v,list) and lo<=len(v)<=hi and all(text(x,500) for x in v) and len(set(map(norm,v)))==len(v)
    if t in ('essay','speaking'):
        allowed.add('rubric')
        if not strings(p.get('rubric'),2,6) or skill!=('writing' if t=='essay' else 'speaking'):raise ValueError('Subjective exercise requires relevant skill and rubric')
    else:
        allowed.update(('key','explanation'))
        if not text(p.get('explanation')):raise ValueError('Explanation required')
        if t in ('mcq','true_false'):
            allowed.add('options');o=p.get('options')
            if not strings(o,2,6) or type(k)!=int or not 0<=k<len(o) or (t=='true_false' and o!=['True','False','Not stated']):raise ValueError('Invalid choices or answer index')
        elif t=='multi_select':
            allowed.update(('options','select_count'));o=p.get('options');n=p.get('select_count')
            if not strings(o,3,8) or type(n)!=int or not 2<=n<len(o) or not isinstance(k,list) or len(k)!=n or any(type(x)!=int or not 0<=x<len(o) for x in k) or len(set(k))!=n:raise ValueError('Invalid multiple selection key')
        elif t in ('cloze','short_answer'):
            if not strings(k,1,8):raise ValueError('Accepted answers required')
        elif t=='reorder':
            allowed.add('tokens');a=p.get('tokens')
            if not strings(a,2,12) or not isinstance(k,list) or any(type(x)!=int for x in k) or sorted(k)!=list(range(len(a))):raise ValueError('Invalid reorder permutation')
        elif t=='matching':
            allowed.update(('left','right'));a,b=p.get('left'),p.get('right')
            if not strings(a,2,8) or not strings(b,2,8) or len(a)!=len(b) or not isinstance(k,list) or any(type(x)!=int for x in k) or sorted(k)!=list(range(len(b))):raise ValueError('Invalid matching key')
    if set(p)-allowed:raise ValueError('Unexpected fields for exercise type')
    if 'stimulus_id' in p:
        if not text(p['stimulus_id'],160) or db is None:raise ValueError('Stimulus requires validation')
        r=db.execute('SELECT kind,skill,exam_scope FROM draft_items WHERE id=?',(p['stimulus_id'],)).fetchone()
        if not r or r[0] not in ('passage','transcript') or r[1]!=skill or r[2] not in ('shared',scope):raise ValueError('Invalid stimulus')
    if skill=='listening' and 'stimulus_id' not in p:raise ValueError('Listening exercise requires audio stimulus')

def check_response(p,value,final=False):
    t=p['exercise_type']
    if t in ('mcq','true_false'):
        if type(value)!=int or not 0<=value<len(p['options']):raise ValueError('Select a valid answer')
    elif t=='multi_select':
        if not isinstance(value,list) or len(value)!=p['select_count'] or any(type(x)!=int or not 0<=x<len(p['options']) for x in value) or len(set(value))!=len(value):raise ValueError('Select the specified number of distinct options')
    elif t in ('reorder','matching'):
        n=len(p['tokens'] if t=='reorder' else p['left']);m=len(p['tokens'] if t=='reorder' else p['right'])
        if not isinstance(value,list) or len(value)!=n or any(type(x)!=int or not 0<=x<m for x in value) or (t=='reorder' and len(set(value))!=n):raise ValueError('Invalid answer sequence')
    elif not isinstance(value,str) or len(value)>8000 or (final and not value.strip()):raise ValueError('Enter a valid response')
    if final and t in ('essay','speaking'):
        from .intelligence import formative
        return {'correct':None,'rubric':p['rubric'],'feedback':'Saved for self-review; no automated proficiency score.','official_score':False,'diagnostics':formative(t,value)}
    if final:
        k=p['key'];correct=norm(value) in list(map(norm,k)) if t in ('cloze','short_answer') else (set(value)==set(k) if t=='multi_select' else value==k)
        return {'correct':correct,'key':k,'explanation':p['explanation'],'official_score':False}
    return None

def setup_content(db):
    db.execute('''CREATE TABLE IF NOT EXISTS author_revisions(id INTEGER PRIMARY KEY, item_id TEXT NOT NULL, action TEXT NOT NULL, snapshot TEXT NOT NULL, actor TEXT NOT NULL, at INTEGER NOT NULL)''')
    db.execute("CREATE TRIGGER IF NOT EXISTS author_no_update BEFORE UPDATE ON author_revisions BEGIN SELECT RAISE(ABORT,'append only'); END")
    db.execute("CREATE TRIGGER IF NOT EXISTS author_no_delete BEFORE DELETE ON author_revisions BEGIN SELECT RAISE(ABORT,'append only'); END")

def install_seed(db):
    setup_content(db)
    items=json.loads((ROOT/'data/phase3_items.json').read_text(encoding='utf8'))
    for i in items:
        validate(i['kind'],i['skill'],i['exam_scope'],i['payload'],db)
        if db.execute('SELECT 1 FROM author_revisions WHERE item_id=?',(i['id'],)).fetchone():continue
        db.execute('INSERT INTO draft_items VALUES(?,?,?,?,?,?,?)',(i['id'],i['kind'],i['skill'],i['exam_scope'],json.dumps(i['payload'],ensure_ascii=False),'pending','original Phase 3 AI-authored draft; not scraped'))
        db.execute('INSERT INTO author_revisions(item_id,action,snapshot,actor,at) VALUES(?,?,?,?,?)',(i['id'],'seed',json.dumps(i,ensure_ascii=False),'seed',int(time.time())))

class Model(BaseModel):model_config=ConfigDict(extra='forbid')
class Author(Model):
    kind:Literal['lesson','exercise'];skill:str;exam_scope:str;payload:dict;revision:str|None=None
class Start(Model):item_id:str=Field(max_length=160)
class ResponseData(Model):response:Any
class Delete(Model):revision:str
class Generate(Model):
    skill:Literal['grammar','vocabulary'];exam_scope:Literal['shared','TOEFL','IELTS','TOEIC'];unit:str=Field(min_length=1,max_length=100);level:Literal['foundation','development','extension'];sentence:str=Field(min_length=5,max_length=500);answer:str=Field(min_length=1,max_length=100);distractors:list[str]=Field(min_length=3,max_length=3);explanation:str=Field(min_length=5,max_length=1000)

def generate_draft(data):
    # Author supplies the semantic facts and explains why the distractors are incorrect.
    # Deterministic choice placement avoids always putting the answer first.
    if data.sentence.count('___')!=1:raise ValueError('Use exactly one ___ blank in the sentence')
    import random
    choices=[data.answer,*data.distractors];random.Random(data.sentence).shuffle(choices)
    p=dict(title=data.sentence[:120],unit=data.unit,level=data.level,exercise_type='mcq',stem=data.sentence,options=choices,key=choices.index(data.answer),explanation=data.explanation)
    validate('exercise',data.skill,data.exam_scope,p)
    return dict(kind='exercise',skill=data.skill,exam_scope=data.exam_scope,payload=p)


def mount(app,auth,catalog,content_db,app_db,mode):
    with connect(content_db) as db:setup_content(db)
    def fail(code,msg):raise HTTPException(code,msg)
    def exercise(id):
        with connect(content_db,True) as db:
            r=catalog.get_row(db,id)
            if not r or r['kind']!='exercise':fail(404,'Exercise unavailable')
            item=safe_item(r,mode)
            sid=item['payload'].get('stimulus_id')
            if sid:
                linked=catalog.get_row(db,sid)
                if not linked:fail(404,'Exercise or stimulus unavailable')
                item['stimulus']=safe_item(linked,mode)
                if linked['kind']=='transcript' and not catalog.media(sid):fail(409,'Audio unavailable')
            return item,json.loads(r['payload_json'])
    @app.get('/api/learning/curriculum')
    def curriculum(request:Request):
        u=auth(request)
        with connect(app_db) as db:done={(r['item_id'],r['fingerprint']) for r in db.execute('SELECT item_id,fingerprint FROM progress WHERE user_id=? AND mode=? AND completed=1',(u['id'],mode))}
        groups={}
        with connect(content_db,True) as db:
            for r in catalog.rows(db):
                if r['kind'] not in ('lesson','exercise') or not r['id'].startswith('p3-'):continue
                i=safe_item(r,mode);p=i['payload'];unit=p.get('unit')
                if not unit:continue
                if i['exam_scope'] not in ('shared',u['track']):continue
                g=groups.setdefault((i['skill'],p['level'],unit),[]);g.append({'id':i['id'],'title':p['title'],'kind':i['kind'],'type':p.get('exercise_type'),'completed':(i['id'],i['revision']) in done})
        out=[]
        for skill in SKILLS:
            previous=None
            for level in ('foundation','development','extension'):
                for (s,l,unit),items in sorted(groups.items()):
                    if (s,l)!=(skill,level):continue
                    items.sort(key=lambda i:(i['kind']!='lesson',i['id']));out.append({'unit':unit,'skill':skill,'level':level,'items':items,'completed':sum(x['completed'] for x in items),'prerequisite':previous});previous=unit
        return {'track':u['track'],'units':out,'levels_are_instructional_not_cefr':True}
    @app.post('/api/learning/sessions',status_code=201)
    def start(data:Start,request:Request):
        u=auth(request,csrf=True);i,p=exercise(data.item_id);now=int(time.time());sid=uuid.uuid4().hex
        with connect(app_db) as db:
            db.execute('BEGIN IMMEDIATE');old=db.execute('SELECT id FROM learning_sessions WHERE user_id=? AND mode=? AND item_id=? AND revision=? AND submitted=0',(u['id'],mode,i['id'],i['revision'])).fetchone()
            if old:return {'id':old['id']}
            db.execute('INSERT INTO learning_sessions(id,user_id,mode,item_id,revision,updated_at) VALUES(?,?,?,?,?,?)',(sid,u['id'],mode,i['id'],i['revision'],now))
        return {'id':sid}
    def owned(db,sid,u):
        row=db.execute('SELECT * FROM learning_sessions WHERE id=? AND user_id=? AND mode=?',(sid,u['id'],mode)).fetchone()
        if not row:fail(404,'Session unavailable')
        return row
    @app.get('/api/learning/sessions/{sid}')
    def get_session(sid:str,request:Request):
        u=auth(request)
        with connect(app_db) as db:r=owned(db,sid,u)
        i,p=exercise(r['item_id'])
        if i['revision']!=r['revision']:fail(409,'Content revised; start a new session')
        return {'id':sid,'item':i,'response':json.loads(r['response']) if r['response'] is not None else None,'submitted':bool(r['submitted']),'result':json.loads(r['result']) if r['submitted'] else None}
    def save(sid,data,request,final):
        u=auth(request,csrf=True)
        with connect(app_db) as db:
            db.execute('BEGIN IMMEDIATE');r=owned(db,sid,u);i,p=exercise(r['item_id'])
            if i['revision']!=r['revision']:fail(409,'Content revised; start a new session')
            if r['submitted']:fail(409,'Session already submitted')
            try:result=check_response(p,data.response,final)
            except ValueError as e:fail(400,str(e))
            now=int(time.time());db.execute('UPDATE learning_sessions SET response=?,result=?,submitted=?,updated_at=? WHERE id=?',(json.dumps(data.response),json.dumps(result) if final else None,int(final),now,sid))
            if final:db.execute('INSERT INTO progress VALUES(?,?,?,?,1,0,?) ON CONFLICT(user_id,item_id,mode) DO UPDATE SET saved=CASE WHEN progress.fingerprint=excluded.fingerprint THEN progress.saved ELSE 0 END,fingerprint=excluded.fingerprint,completed=1,updated_at=excluded.updated_at',(u['id'],i['id'],mode,i['revision'],now))
        return result if final else {'saved':True}
    @app.put('/api/learning/sessions/{sid}')
    def autosave(sid:str,data:ResponseData,request:Request):return save(sid,data,request,False)
    @app.post('/api/learning/sessions/{sid}/submit')
    def submit(sid:str,data:ResponseData,request:Request):return save(sid,data,request,True)
    @app.get('/api/learning/history')
    def history(request:Request):
        u=auth(request)
        with connect(app_db) as db:rows=db.execute('SELECT id,item_id,revision,submitted,updated_at FROM learning_sessions WHERE user_id=? AND mode=? ORDER BY updated_at DESC LIMIT 100',(u['id'],mode)).fetchall()
        out=[]
        for r in rows:
            i=catalog.get(r['item_id'])
            if i and i['revision']==r['revision']:out.append({**dict(r),'title':i['payload']['title']})
        return {'items':out}
    @app.delete('/api/learning/sessions/{sid}')
    def delete_session(sid:str,request:Request):
        u=auth(request,csrf=True)
        with connect(app_db) as db:owned(db,sid,u);db.execute('DELETE FROM learning_sessions WHERE id=?',(sid,))
        return {'ok':True}
    @app.post('/api/admin/generate')
    def generate(data:Generate,request:Request):
        auth(request,('admin',),True)
        try:return generate_draft(data)
        except ValueError as e:fail(400,str(e))
    @app.get('/api/admin/authoring')
    def author_list(request:Request,q:str=Query('',max_length=120),offset:int=Query(0,ge=0)):
        auth(request,('admin',))
        with connect(content_db,True) as db:
            sql="FROM draft_items d JOIN review_targets t ON t.target_type='draft' AND t.target_id=d.id WHERE (d.id LIKE 'p3-%' OR ((d.id LIKE 'p4-%' OR d.id LIKE 'p5-%' OR d.id LIKE 'p6-%' OR d.id LIKE 'p7-%') AND d.kind IN ('exercise','lesson'))) AND instr(lower(d.payload_json),lower(?))>0" if q else "FROM draft_items d JOIN review_targets t ON t.target_type='draft' AND t.target_id=d.id WHERE (d.id LIKE 'p3-%' OR ((d.id LIKE 'p4-%' OR d.id LIKE 'p5-%' OR d.id LIKE 'p6-%' OR d.id LIKE 'p7-%') AND d.kind IN ('exercise','lesson')))"
            args=(q,) if q else ();total=db.execute('SELECT count(*) '+sql,args).fetchone()[0];rows=db.execute('SELECT d.*,t.fingerprint '+sql+' ORDER BY d.id LIMIT 20 OFFSET ?',(*args,offset)).fetchall()
            return {'total':total,'offset':offset,'items':[{'id':r['id'],'kind':r['kind'],'skill':r['skill'],'exam_scope':r['exam_scope'],'payload':json.loads(r['payload_json']),'revision':fingerprint(r)} for r in rows]}
    def write_author(id,data,request):
        u=auth(request,('admin',),True);new=id is None;id=id or 'p3-custom-'+uuid.uuid4().hex
        if not id.startswith(('p3-','p4-','p5-','p6-','p7-')):fail(403,'Legacy content is managed by Phase 1 import tools')
        with connect(content_db) as db:
            db.execute('BEGIN IMMEDIATE');old=db.execute("SELECT d.*,t.fingerprint FROM draft_items d JOIN review_targets t ON t.target_type='draft' AND t.target_id=d.id WHERE d.id=?",(id,)).fetchone()
            if not new and not old:fail(404,'Draft not found')
            if old and fingerprint(old)!=data.revision:fail(409,'Draft changed; reload')
            if old and id.startswith(('p4-','p5-','p6-','p7-')):
                prev=json.loads(old['payload_json'])
                if old['kind'] not in ('lesson','exercise') or (data.kind,data.skill,data.exam_scope,data.payload.get('unit'),data.payload.get('exercise_type'))!=(old['kind'],old['skill'],old['exam_scope'],prev.get('unit'),prev.get('exercise_type')):fail(400,'Exam seed task identity is fixed; edit the content only')
            try:validate(data.kind,data.skill,data.exam_scope,data.payload,db)
            except ValueError as e:fail(400,str(e))
            duplicate=db.execute("SELECT id FROM draft_items WHERE id<>? AND kind=? AND skill=? AND (lower(trim(json_extract(payload_json,'$.stem')))=lower(trim(?)) OR (?='lesson' AND lower(trim(json_extract(payload_json,'$.title')))=lower(trim(?)))) LIMIT 1",(id,data.kind,data.skill,data.payload.get('stem'),data.kind,data.payload['title'])).fetchone()
            if duplicate and not (old and id.startswith(('p4-','p5-','p6-','p7-')) and json.loads(old['payload_json']).get('stem')==data.payload.get('stem')):fail(409,'Duplicate stem or lesson title')
            # Each edit has a unique origin stamp; even reverting text requires fresh review.
            origin='original authored draft; revision '+uuid.uuid4().hex
            db.execute('INSERT INTO draft_items VALUES(?,?,?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET kind=excluded.kind,skill=excluded.skill,exam_scope=excluded.exam_scope,payload_json=excluded.payload_json,status=excluded.status,origin=excluded.origin',(id,data.kind,data.skill,data.exam_scope,json.dumps(data.payload,ensure_ascii=False),'pending',origin))
            db.execute('INSERT INTO author_revisions(item_id,action,snapshot,actor,at) VALUES(?,?,?,?,?)',(id,'create' if new else 'edit',json.dumps(data.model_dump(),ensure_ascii=False),str(u['id']),int(time.time())))
        with connect(app_db) as db:audit(db,u['id'],'author_write',id)
        return {'id':id,'status':'pending'}
    @app.post('/api/admin/authoring',status_code=201)
    def create(data:Author,request:Request):return write_author(None,data,request)
    @app.put('/api/admin/authoring/{id}')
    def update(id:str,data:Author,request:Request):return write_author(id,data,request)
    @app.delete('/api/admin/authoring/{id}')
    def remove(id:str,data:Delete,request:Request):
        u=auth(request,('admin',),True)
        if not id.startswith(('p3-','p4-','p5-','p6-','p7-')):fail(403,'Legacy content cannot be deleted here')
        with connect(content_db) as db:
            db.execute('BEGIN IMMEDIATE');r=db.execute("SELECT d.*,t.fingerprint FROM draft_items d JOIN review_targets t ON t.target_type='draft' AND t.target_id=d.id WHERE d.id=?",(id,)).fetchone()
            if not r:fail(404,'Draft unavailable')
            if fingerprint(r)!=data.revision:fail(409,'Draft changed')
            if r['kind'] not in ('lesson','exercise'):fail(403,'Stimulus assets are managed separately')
            db.execute('INSERT INTO author_revisions(item_id,action,snapshot,actor,at) VALUES(?,?,?,?,?)',(id,'archive',json.dumps(dict(r)),str(u['id']),int(time.time())));db.execute('DELETE FROM draft_items WHERE id=?',(id,))
        with connect(app_db) as db:audit(db,u['id'],'author_archive',id)
        return {'ok':True}
    @app.get('/api/admin/authoring/{id}/history')
    def author_history(id:str,request:Request):
        auth(request,('admin',))
        with connect(content_db,True) as db:return {'items':[dict(r) for r in db.execute('SELECT * FROM author_revisions WHERE item_id=? ORDER BY id DESC LIMIT 100',(id,))]}
