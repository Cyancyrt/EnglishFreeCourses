"""Versioned, formative TOEFL section practice. No official score conversion or adaptive simulation."""
import json,time,uuid
from fastapi import Request,HTTPException
from pydantic import BaseModel,ConfigDict,Field
from typing import Any
from pydantic import StrictBool
from .core import ROOT,connect
from .catalog import safe_item
from .learning import check_response

VERSION='2026-01-21'
TASKS={
'itp_short':('Short conversations','listening','mcq'),'itp_long':('Long conversations','listening','mcq'),'itp_talk':('Talks','listening','mcq'),
'itp_structure':('Sentence completion','grammar','mcq'),'itp_error':('Written expression / error identification','grammar','mcq'),'itp_reading':('Reading comprehension','reading','mcq'),
'itp_read_aloud':('Read aloud','speaking','speaking'),'itp_independent':('Independent speaking','speaking','speaking'),'itp_integrated':('Integrated speaking (short audio and situation)','speaking','speaking'),
'ibt_words':('Complete the Words','reading','cloze'),'ibt_daily':('Read in Daily Life','reading','mcq'),'ibt_academic':('Read an Academic Passage','reading','mcq'),
'ibt_response':('Listen and Choose a Response','listening','mcq'),'ibt_conversation':('Listen to a Conversation','listening','mcq'),'ibt_announcement':('Listen to an Announcement','listening','mcq'),'ibt_talk':('Listen to an Academic Talk','listening','mcq'),
'ibt_sentence':('Build a Sentence','writing','reorder'),'ibt_email':('Write an Email','writing','essay'),'ibt_discussion':('Write for an Academic Discussion','writing','essay'),'ibt_repeat':('Listen and Repeat','speaking','speaking'),'ibt_interview':('Take an Interview','speaking','speaking')}
BANK=json.loads((ROOT/'data/toefl_tasks.json').read_text(encoding='utf8'))
assert set(BANK)==set(TASKS) and len({i for ids in BANK.values() for i in ids})==sum(map(len,BANK.values()))

def section(name,items,minutes,groups,practice,scale=None):
    return dict(name=name,official_items=items,official_minutes=minutes,task_groups=groups,practice_seconds=practice,official_scale=scale)
def itp(level):
    a=level==1
    return {'listening':section('Listening Comprehension',50 if a else 30,35 if a else 22,['itp_short','itp_long','itp_talk'],420,'31–68' if a else '20–50'), 'structure':section('Structure and Written Expression',40 if a else 25,25 if a else 17,['itp_structure','itp_error'],480,'31–68' if a else '20–50'), 'reading':section('Reading Comprehension' if a else 'Reading and Vocabulary',50 if a else 40,55 if a else 31,['itp_reading'],300,'31–67' if a else '20–50')}
PROFILES={
'itp-l1':dict(name='TOEFL ITP Level 1',version='itp-2026-reference',official_score='310–677',official_adaptive=False,sections=itp(1)),
'itp-l2':dict(name='TOEFL ITP Level 2',version='itp-2026-reference',official_score='200–500',official_adaptive=False,sections=itp(2)),
'itp-speaking':dict(name='TOEFL ITP optional digital Speaking',version='itp-2026-reference',official_score='31–68 (separate)',official_adaptive=False,sections={'speaking':section('Optional speaking',4,15,['itp_read_aloud','itp_independent','itp_integrated'],480,'31–68')}),
'ibt-2026':dict(name='TOEFL iBT 2026',version=VERSION,official_score='1–6; comparable 0–120 overall during transition',official_adaptive=True,sections={
'reading':section('Reading',50,30,['ibt_words','ibt_daily','ibt_academic'],600,'1–6'),'listening':section('Listening',47,29,['ibt_response','ibt_conversation','ibt_announcement','ibt_talk'],540,'1–6'),'writing':section('Writing',12,23,['ibt_sentence','ibt_email','ibt_discussion'],900,'1–6'),'speaking':section('Speaking',11,8,['ibt_repeat','ibt_interview'],480,'1–6')})}
SOURCES=['https://www.ets.org/toefl/test-takers/ibt/about/content.html?version=after-jan-2026','https://www.ets.org/toefl/itp/test-content.html','https://www.ets.org/toefl/itp/scoring..html']
class Model(BaseModel):model_config=ConfigDict(extra='forbid')
class Start(Model):
    profile:str=Field(max_length=40);section:str=Field(max_length=40);task:str|None=Field(default=None,max_length=40)
class Answer(Model):
    item_id:str=Field(max_length=160);response:Any

class Flag(BaseModel):
    model_config=ConfigDict(extra='forbid')
    item_id:str=Field(max_length=160);flagged:StrictBool

def mount(app,auth,catalog,content_db,app_db,mode, *, config=None):
    # SQL identifiers are internal constants, never request values.
    exam,scope,prefix,PROFILES,TASKS,BANK,SOURCES,notice,audio_groups = config or ('toefl','TOEFL','p4-',globals()['PROFILES'],globals()['TASKS'],globals()['BANK'],globals()['SOURCES'],'Independent short practice; shared ITP levels are not difficulty-calibrated; iBT drills are not adaptive. No official scaled scores.',('ibt_repeat','itp_integrated'))
    if exam not in ('toefl','ielts','toeic'):raise ValueError('Unsupported exam')
    table=exam+'_attempts'
    route='/api/'+exam
    def fail(status,detail):raise HTTPException(status,detail)
    def item(db,id,group):
        row=catalog.get_row(db,id)
        if not row or row['kind']!='exercise' or row['exam_scope']!=scope:return None
        pub=safe_item(row,mode);private=json.loads(row['payload_json']);_,skill,typ=TASKS[group]
        if row['skill']!=skill or private.get('exercise_type')!=typ or private.get('unit')!=group:return None
        sid=private.get('stimulus_id')
        if sid:
            linked=catalog.get_row(db,sid)
            if not linked or linked['skill']!=skill or linked['exam_scope'] not in ('shared',scope):return None
            pub['stimulus']=safe_item(linked,mode)
            if linked['kind']=='transcript' and not catalog.media(sid):return None
        if skill=='listening' or group in audio_groups:
            if not sid or pub.get('stimulus',{}).get('kind')!='transcript':return None
        pub['task']=group;pub['task_name']=TASKS[group][0]
        return pub,private
    def get_attempt(db,id,uid):
        r=db.execute(f'SELECT * FROM {table} WHERE id=? AND user_id=? AND mode=?',(id,uid,mode)).fetchone()
        if not r:fail(404,scope+' session unavailable.')
        return r
    def resolve(r):
        result=[]
        with connect(content_db,True) as c:
            for slot in json.loads(r['slots']):
                it=item(c,slot['id'],slot['task'])
                if not it or it[0]['revision']!=slot['revision']:fail(409,'A question or stimulus changed or was withdrawn. Abandon this session and start again.')
                result.append(it)
        return result
    def finalize(db,r,items,reason):
        if r['state']!='active':return r
        answers=json.loads(r['answers']);feedback={};objective=correct=subjective=subjective_submitted=answered=0
        for pub,p in items:
            value=answers.get(pub['id']);sub=p['exercise_type'] in ('essay','speaking')
            if sub:subjective+=1
            else:objective+=1
            if value is None:
                # Reveal expected answer only after closing the timed practice.
                feedback[pub['id']]={'correct':None if sub else False,'unanswered':True,'official_score':False,**({'rubric':p['rubric']} if sub else {'key':p['key'],'explanation':p['explanation']})}
                continue
            result=check_response(p,value,True)
            if (exam=='ielts' or (exam=='toeic' and pub['task']=='wr_opinion')) and p['exercise_type']=='essay':
                minimum=300 if exam=='toeic' else (150 if pub['task'].endswith('_w1') else 250)
                words=len(value.split())
                result.update(word_count=words,minimum_words=minimum,meets_word_target=words>=minimum)
            feedback[pub['id']]=result;answered+=1
            if sub:subjective_submitted+=1
            elif result['correct']:correct+=1
        summary=dict(objective_total=objective,correct=correct,accuracy=round(100*correct/objective,1) if objective else None,subjective_total=subjective,subjective_submitted=subjective_submitted,answered=answered,total=len(items),official_score=False,reason=reason)
        db.execute(f"UPDATE {table} SET state='finished',finished_at=?,summary=?,feedback=? WHERE id=? AND state='active'",(int(time.time()),json.dumps(summary),json.dumps(feedback),r['id']))
        return get_attempt(db,r['id'],r['user_id'])
    def payload(r,items):
        return dict(id=r['id'],profile=r['profile'],version=r['version'],section=r['section'],task=r['task'],state=r['state'],deadline=r['deadline'],server_now=int(time.time()),items=[x[0] for x in items],answers=json.loads(r['answers']),flags=json.loads(r['flags']),summary=json.loads(r['summary']) if r['summary'] else None,feedback=json.loads(r['feedback']) if r['feedback'] else None,official_score=False)
    @app.get(route+'/profiles')
    def profiles(request:Request):
        auth(request);availability={}
        with connect(content_db,True) as db:
            for group,ids in BANK.items():availability[group]=sum(item(db,i,group) is not None for i in ids)
        return dict(profiles=[dict(id=k,**v) for k,v in PROFILES.items()],tasks={k:dict(name=v[0],skill=v[1],type=v[2],available=availability[k]) for k,v in TASKS.items()},sources=SOURCES,notice=notice)
    @app.get(route+'/lessons')
    def lessons(request:Request):
        auth(request)
        with connect(content_db,True) as db:return {'items':[safe_item(r,mode) for r in catalog.rows(db) if r['kind']=='lesson' and r['id'].startswith(prefix)]}
    @app.post(route+'/attempts',status_code=201)
    def start(data:Start,request:Request):
        u=auth(request,csrf=True);prof=PROFILES.get(data.profile);sec=prof['sections'].get(data.section) if prof else None
        if not sec or (data.task is not None and data.task not in sec['task_groups']):fail(400,'Invalid profile, section or task.')
        groups=[data.task] if data.task else sec['task_groups'];items=[]
        with connect(content_db,True) as c:
            for group in groups:
                group_items=[x for id in BANK[group] if (x:=item(c,id,group)) is not None]
                if not group_items:fail(409,'No available content for every requested task; review content or select an available task.')
                items.extend([group_items[uuid.uuid4().int%len(group_items)]] if exam=='ielts' and data.section in ('writing','speaking') else group_items)
        # Keep stimulus-linked items contiguous, and task order stable for study.
        slots=[dict(id=p['id'],task=p['task'],revision=p['revision']) for p,_ in items];now=int(time.time());duration=sec['practice_seconds'] if not data.task else max(90,round(sec['practice_seconds']/len(sec['task_groups'])))
        if exam=='ielts' and data.task and data.section=='writing':duration=1200 if data.task.endswith('_w1') else 2400
        if exam=='toeic' and data.task:
            duration={'wr_picture':480,'wr_request':1200,'wr_opinion':1800,'sp_read':180,'sp_picture':150,'sp_response':90,'sp_info':120,'sp_opinion':105}.get(data.task,duration)
        with connect(app_db) as db:
            db.execute('BEGIN IMMEDIATE')
            # One open attempt per user/mode, including expired attempts awaiting finalization.
            if db.execute(f"SELECT 1 FROM {table} WHERE user_id=? AND mode=? AND state='active'",(u['id'],mode)).fetchone():fail(409,'Resume or abandon your existing '+scope+' session first.')
            ident=uuid.uuid4().hex
            db.execute(f'INSERT INTO {table}(id,user_id,mode,profile,version,section,task,slots,answers,started_at,deadline,state) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)',(ident,u['id'],mode,data.profile,prof['version'],data.section,data.task,json.dumps(slots),'{}',now,now+duration,'active'))
            return payload(get_attempt(db,ident,u['id']),items)
    @app.get(route+'/attempts')
    def history(request:Request):
        u=auth(request)
        with connect(app_db) as db:
            out=[]
            for r in db.execute(f'SELECT id,profile,version,section,task,state,started_at,deadline,finished_at,summary FROM {table} WHERE user_id=? AND mode=? ORDER BY started_at DESC,rowid DESC LIMIT 100',(u['id'],mode)):
                d=dict(r);d['summary']=json.loads(d['summary']) if d['summary'] else None;out.append(d)
        return {'items':out}
    @app.get(route+'/attempts/{ident}')
    def view(ident:str,request:Request):
        u=auth(request)
        with connect(app_db) as db:
            db.execute('BEGIN IMMEDIATE');r=get_attempt(db,ident,u['id'])
            if r['state']=='abandoned':fail(409,'Session abandoned.')
            items=resolve(r)
            if r['state']=='active' and int(time.time())>=r['deadline']:r=finalize(db,r,items,'expired')
            return payload(r,items)
    @app.put(route+'/attempts/{ident}/response')
    def save(ident:str,data:Answer,request:Request):
        u=auth(request,csrf=True)
        with connect(app_db) as db:
            db.execute('BEGIN IMMEDIATE');r=get_attempt(db,ident,u['id'])
            if r['state']!='active' or int(time.time())>=r['deadline']:fail(409,'Session closed or time expired. Reload the session for results.')
            items=resolve(r);match=next((p for pub,p in items if pub['id']==data.item_id),None)
            if match is None:fail(400,'Question not in session.')
            answers=json.loads(r['answers'])
            if data.response is None:answers.pop(data.item_id,None)
            else:
                try:check_response(match,data.response,True)
                except ValueError as e:fail(400,str(e))
                answers[data.item_id]=data.response
            if int(time.time())>=r['deadline']:fail(409,'Time expired. Reload for results.')
            db.execute(f'UPDATE {table} SET answers=? WHERE id=?',(json.dumps(answers),ident));return {'saved':True,'answered':len(answers)}
    @app.put(route+'/attempts/{ident}/flag')
    def flag(ident:str,data:Flag,request:Request):
        u=auth(request,csrf=True)
        with connect(app_db) as db:
            db.execute('BEGIN IMMEDIATE');r=get_attempt(db,ident,u['id'])
            if r['state']!='active' or int(time.time())>=r['deadline']:fail(409,'Session closed or time expired.')
            if data.item_id not in {pub['id'] for pub,_ in resolve(r)}:fail(400,'Question not in session.')
            flags=set(json.loads(r['flags']))
            if data.flagged:flags.add(data.item_id)
            else:flags.discard(data.item_id)
            if int(time.time())>=r['deadline']:fail(409,'Time expired.')
            db.execute(f'UPDATE {table} SET flags=? WHERE id=?',(json.dumps(sorted(flags)),ident))
            return {'flags':sorted(flags)}
    @app.post(route+'/attempts/{ident}/finish')
    def finish(ident:str,request:Request):
        u=auth(request,csrf=True)
        with connect(app_db) as db:
            db.execute('BEGIN IMMEDIATE');r=get_attempt(db,ident,u['id'])
            if r['state']=='abandoned':fail(409,'Session abandoned.')
            items=resolve(r);r=finalize(db,r,items,'expired' if int(time.time())>=r['deadline'] else 'submitted');return payload(r,items)
    @app.post(route+'/attempts/{ident}/abandon')
    def abandon(ident:str,request:Request):
        u=auth(request,csrf=True)
        with connect(app_db) as db:
            db.execute('BEGIN IMMEDIATE');r=get_attempt(db,ident,u['id'])
            if r['state']!='active':fail(409,'Session not active.')
            db.execute(f"UPDATE {table} SET state='abandoned',finished_at=? WHERE id=?",(int(time.time()),ident));return {'ok':True}
