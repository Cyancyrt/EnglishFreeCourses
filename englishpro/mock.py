"""Fixed-count, original mock practice with sequential server-timed sections.
Not a calibrated or adaptive official test; breaks are untimed and audio replay is permitted.
"""
import json,time,uuid
from fastapi import Request,HTTPException
from pydantic import BaseModel,ConfigDict,Field
from typing import Any
from pydantic import StrictBool
from .core import ROOT,connect
from .catalog import safe_item
from .learning import check_response
from . import toefl,ielts,toeic
from .exam_forms import ITEMS as READING_B, ROUTING
from .exam_readiness import points,form_hash
# Specific remediation for the new independently authored forms; not a causal diagnosis.
READING_LESSONS={'True / False / Not Given':'sch-028','Multiple choice':'course-076','Sentence completion':'sch-030','Complete the Words (mini)':'sch-013','Read in Daily Life':'sch-014','Read an Academic Passage':'sch-015'}
BANK=json.loads((ROOT/'data/mock_tasks.json').read_text(encoding='utf8'))
MODULES={'toefl':toefl,'ielts':ielts,'toeic':toeic}
# Explicit per-task quotas, including the smaller ITP form and one IELTS prompt per part.
QUOTAS={('toefl','itp-l2','listening'):{'itp_short':12,'itp_long':9,'itp_talk':9},('toefl','itp-l2','structure'):{'itp_structure':15,'itp_error':10},('toefl','itp-l2','reading'):{'itp_reading':40},('toefl','ibt-2026','writing'):{'ibt_sentence':10,'ibt_email':1,'ibt_discussion':1}}
for profile,p in ielts.PROFILES.items():
    for sec in ('speaking','writing'):QUOTAS['ielts',profile,sec]={g:1 for g in p['sections'][sec]['task_groups']}
class Start(BaseModel):
    model_config=ConfigDict(extra='forbid')
    exam:str=Field(max_length=12);profile:str=Field(max_length=40)
class Answer(BaseModel):
    model_config=ConfigDict(extra='forbid')
    item_id:str=Field(max_length=160);response:Any

class Flag(BaseModel):
    model_config=ConfigDict(extra='forbid')
    item_id:str=Field(max_length=160);flagged:StrictBool

def blueprint(exam,profile):
    if (exam,profile)==('ielts','academic-reading-b'):return [dict(id='reading',name='Academic Reading B',seconds=3600,items=40,quota={'ac_reading_b':40})]
    if (exam,profile)==('toefl','ibt-reading-routing'):return [dict(id='router',name='Reading · Router',seconds=480,items=6,quota={'routing_router':6}),dict(id='reading',name='Reading · Stage 2',seconds=480,items=6,quota={'routing_foundation':6})]
    p=MODULES[exam].PROFILES[profile];out=[]
    for sec,s in p['sections'].items():
        quota=QUOTAS.get((exam,profile,sec),{g:len(BANK[exam][g]) for g in s['task_groups']})
        assert sum(quota.values())==s['official_items'],(exam,profile,sec,quota)
        out.append(dict(id=sec,name=s['name'],seconds=780 if s['official_minutes']=='11–14' else s['official_minutes']*60,items=s['official_items'],quota=quota))
    return out

def mount(app,auth,catalog,content_db,app_db,mode):
    def fail(code,msg):raise HTTPException(code,msg)
    def resolve_item(db,exam,g,id,cache):
        if g=='ac_reading_b':return READING_B.get(id) if exam=='ielts' and mode=='preview' else None
        if g.startswith('routing_'):
            item=ROUTING.get(id);return item if exam=='toefl' and mode=='preview' and item and item[0]['task']==g else None
        mod=MODULES[exam];r=catalog.get_row(db,id)
        if not r or r['kind']!='exercise' or r['exam_scope']!=exam.upper():return None
        p=json.loads(r['payload_json']);_,skill,typ=mod.TASKS[g]
        if r['skill']!=skill or p.get('unit')!=g or p.get('exercise_type')!=typ:return None
        pub=safe_item(r,mode);pub.update(task=g,task_name=mod.TASKS[g][0]);sid=p.get('stimulus_id')
        if sid:
            if sid not in cache:
                linked=catalog.get_row(db,sid);cache[sid]=safe_item(linked,mode) if linked and linked['kind'] in ('passage','transcript') and (linked['kind']!='transcript' or catalog.media(sid)) else None
            if not cache[sid] or cache[sid]['skill']!=skill or cache[sid]['exam_scope'] not in ('shared',exam.upper()):return None
            pub['stimulus']=cache[sid]
        if (skill=='listening' or g in ('ibt_repeat','itp_integrated')) and pub.get('stimulus',{}).get('kind')!='transcript':return None
        return pub,p
    def plan(exam,profile,cache=None):
        sections=[];cache={} if cache is None else cache;missing=[]
        with connect(content_db,True) as db:
            for sec in blueprint(exam,profile):
                slots=[]
                for g,n in sec['quota'].items():
                    valid=[]
                    for id in (READING_B if g=='ac_reading_b' else [i for i,x in ROUTING.items() if x[0]['task']==g] if g.startswith('routing_') else BANK[exam][g]):
                        x=resolve_item(db,exam,g,id,cache)
                        if x:valid.append(x[0])
                        if len(valid)>=n:break
                    if len(valid)<n:missing.append(dict(section=sec['id'],task=g,needed=n,available=len(valid)))
                    # Fixed form. Never fill quota with duplicates or a different task.
                    slots.extend(dict(id=x['id'],revision=x['revision'],task=g,stimulus_revision=x.get('stimulus',{}).get('revision')) for x in valid[:n])
                sections.append({**sec,'slots':slots})
        return sections,missing
    def owned(db,id,uid):
        r=db.execute('SELECT * FROM mock_attempts WHERE id=? AND user_id=? AND mode=?',(id,uid,mode)).fetchone()
        if not r:fail(404,'Mock session unavailable.')
        return r
    def resolve(r,index):
        sec=json.loads(r['sections'])[index];items=[];cache={}
        with connect(content_db,True) as db:
            for s in sec['slots']:
                v=resolve_item(db,r['exam'],s['task'],s['id'],cache)
                if not v or v[0]['revision']!=s['revision'] or ('stimulus_revision' in s and s['stimulus_revision']!=v[0].get('stimulus',{}).get('revision')):fail(409,'Content changed or withdrawn. Abandon this mock and start again.')
                items.append(v)
        return items
    def close_section(db,r,reason):
        if r['state']!='active':return r
        index=r['section_index'];sections=json.loads(r['sections']);sec=sections[index];answers=json.loads(r['answers']);results=json.loads(r['results']);feedback={};n=k=sub=submitted=answered=0;diagnostic_points=diagnostic_max=0;tasks={}
        for pub,p in resolve(r,index):
            id=pub['id'];v=answers.get(id);subject=p['exercise_type'] in ('essay','speaking');sub+=int(subject);n+=int(not subject)
            if v is None:f={'correct':None if subject else False,'unanswered':True,**({'rubric':p['rubric']} if subject else {'key':p['key'],'explanation':p['explanation']}),'official_score':False}
            else:
                f=check_response(p,v,True);answered+=1;submitted+=int(subject);k+=int(f['correct'] is True)
                if p['exercise_type']=='essay' and (r['exam']=='ielts' or (r['exam']=='toeic' and pub['task']=='wr_opinion')):
                    minimum=300 if r['exam']=='toeic' else 150 if pub['task'].endswith('_w1') else 250
                    f.update(word_count=len(v.split()),minimum_words=minimum,meets_word_target=len(v.split())>=minimum)
            earned,possible=points(p,v);diagnostic_points+=earned;diagnostic_max+=possible
            t=tasks.setdefault(pub['task_name'],dict(items=0,answered=0,points=0,maximum=0));t['items']+=1;t['answered']+=int(v is not None);t['points']+=earned;t['maximum']+=possible
            if r['profile'] in ('academic-reading-b','ibt-reading-routing') and pub['task_name'] in READING_LESSONS:
                f['related_course']=READING_LESSONS[pub['task_name']]
            feedback[id]=f
        results.append(dict(section=sec['id'],reason=reason,objective_total=n,correct=k,accuracy=round(k/n*100,1) if n else None,subjective_total=sub,subjective_submitted=submitted,answered=answered,feedback=feedback,diagnostic_points=diagnostic_points,diagnostic_max=diagnostic_max,tasks=tasks))
        if r['profile']=='ibt-reading-routing' and index==0:
            # Demonstration rule only; never treated as calibrated difficulty or official scoring.
            route='advanced' if k>=4 else 'foundation';g='routing_'+route
            sections[1].update(name='Reading · '+route.title()+' route',quota={g:6},slots=[dict(id=x[0]['id'],revision=x[0]['revision'],task=g,stimulus_revision=x[0].get('stimulus',{}).get('revision')) for x in ROUTING.values() if x[0]['task']==g])
        state='finished' if index==len(sections)-1 else 'between';now=int(time.time())
        db.execute('UPDATE mock_attempts SET state=?,results=?,sections=?,finished_at=?,deadline=NULL WHERE id=?',(state,json.dumps(results),json.dumps(sections),now if state=='finished' else None,r['id']));return owned(db,r['id'],r['user_id'])
    def payload(r,review=None,compact=False):
        sections=json.loads(r['sections']);results=json.loads(r['results']);index=r['section_index'];state=r['state'];out=dict(id=r['id'],exam=r['exam'],profile=r['profile'],version=r['version'],state=state,section_index=index,sections=[{k:s[k] for k in ('id','name','seconds','items')} for s in sections],deadline=r['deadline'],server_now=int(time.time()),official_score=False,items=[],answers={},flags=[],feedback=None,summary=None)
        if state=='active' or state=='finished' and review is not None:
            j=index if state=='active' else review
            if not 0<=j<len(sections):fail(400,'Invalid review section.')
            items=resolve(r,j);ids={x[0]['id'] for x in items};out.update(items=[x[0] for x in items],answers={k:v for k,v in json.loads(r['answers']).items() if k in ids},flags=[k for k in json.loads(r['flags']) if k in ids],review_index=j)
            if state=='finished':out['feedback']=results[j]['feedback']
        if state=='finished':
            total=sum(x['objective_total'] for x in results);correct=sum(x['correct'] for x in results)
            out['summary']=dict(form_hash=form_hash(sections),objective_total=total,correct=correct,accuracy=round(100*correct/total,1) if total else None,sections=[{k:v for k,v in x.items() if k!='feedback'} for x in results],subjective_total=sum(x['subjective_total'] for x in results),subjective_submitted=sum(x['subjective_submitted'] for x in results))
        if compact and out['items']:
            # Deduplicate repeated long passages/audio metadata in network responses.
            stimuli={};items=[]
            for item in out['items']:
                item=dict(item);stim=item.pop('stimulus',None)
                if stim:
                    ref=stim['id']+':'+str(stim.get('revision',''));stimuli[ref]=stim;item['stimulus_ref']=ref
                items.append(item)
            out.update(items=items,stimuli=stimuli)
        return out
    @app.get('/api/mock/profiles')
    def profiles(request:Request):
        auth(request);out=[];shared_stimuli={}
        for exam,mod in MODULES.items():
            for key,p in mod.PROFILES.items():
                secs,missing=plan(exam,key,shared_stimuli);out.append(dict(exam=exam,profile=key,name=p['name'],version=p['version'],sections=[{k:s[k] for k in ('id','name','seconds','items')} for s in secs],available=not missing,missing=missing,adaptive=False))
        extra=[]
        if mode=='preview':
            secs,missing=plan('ielts','academic-reading-b');extra.append(dict(exam='ielts',profile='academic-reading-b',name='IELTS Academic Reading · Form B',version='ep-reading-b-1',sections=[{k:s[k] for k in ('id','name','seconds','items')} for s in secs],available=not missing,missing=missing,adaptive=False))
            secs,missing=plan('toefl','ibt-reading-routing');extra.append(dict(exam='toefl',profile='ibt-reading-routing',name='TOEFL Reading · Routing Pilot',version='ep-routing-1',sections=[{k:s[k] for k in ('id','name','seconds','items')} for s in secs],available=not missing,missing=missing,adaptive=True,experimental=True))
        return dict(profiles=out,supplemental=extra,notice='Fixed-count forms and a small experimental routing pilot are not official or calibrated. Audio replay, pauses between sections and simplified question scoring are permitted.')
    @app.post('/api/mock/attempts',status_code=201)
    def start(data:Start,request:Request):
        u=auth(request,csrf=True)
        extra=(data.exam,data.profile) in (('ielts','academic-reading-b'),('toefl','ibt-reading-routing')) and mode=='preview'
        if not extra and (data.exam not in MODULES or data.profile not in MODULES[data.exam].PROFILES):fail(400,'Invalid mock profile.')
        secs,missing=plan(data.exam,data.profile)
        if missing:fail(409,'Insufficient available content for this full-count form.')
        ids=[s['id'] for sec in secs for s in sec['slots']]
        if len(ids)!=len(set(ids)):fail(409,'Duplicate items in mock form.')
        now=int(time.time());ident=uuid.uuid4().hex
        with connect(app_db) as db:
            db.execute('BEGIN IMMEDIATE')
            if db.execute("SELECT 1 FROM mock_attempts WHERE user_id=? AND mode=? AND state IN ('active','between')",(u['id'],mode)).fetchone():fail(409,'Resume or abandon the existing mock first.')
            db.execute('INSERT INTO mock_attempts(id,user_id,mode,exam,profile,version,sections,section_index,answers,results,started_at,deadline,state) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)',(ident,u['id'],mode,data.exam,data.profile,('ep-reading-b-1' if data.profile=='academic-reading-b' else 'ep-routing-1' if extra else MODULES[data.exam].PROFILES[data.profile]['version']),json.dumps(secs),0,'{}','[]',now,now+secs[0]['seconds'],'active'))
            return payload(owned(db,ident,u['id']))
    @app.get('/api/mock/attempts')
    def history(request:Request):
        u=auth(request)
        with connect(app_db) as db:return {'items':[dict(r) for r in db.execute('SELECT id,exam,profile,state,section_index,started_at,finished_at FROM mock_attempts WHERE user_id=? AND mode=? ORDER BY started_at DESC,rowid DESC LIMIT 100',(u['id'],mode))]}
    @app.get('/api/mock/attempts/{id}')
    def view(id:str,request:Request,review:int|None=None,compact:bool=False):
        u=auth(request)
        with connect(app_db) as db:
            db.execute('BEGIN IMMEDIATE');r=owned(db,id,u['id'])
            if r['state']=='abandoned':fail(409,'Mock abandoned.')
            if r['state']=='active' and int(time.time())>=r['deadline']:r=close_section(db,r,'expired')
            if review is not None and r['state']!='finished':fail(409,'Review is available only after all sections finish.')
            return payload(r,review,compact)
    @app.put('/api/mock/attempts/{id}/response')
    def save(id:str,data:Answer,request:Request):
        u=auth(request,csrf=True)
        with connect(app_db) as db:
            db.execute('BEGIN IMMEDIATE');r=owned(db,id,u['id'])
            if r['state']!='active' or int(time.time())>=r['deadline']:fail(409,'Section closed or expired. Reload to continue.')
            sec=json.loads(r['sections'])[r['section_index']];slot=next((s for s in sec['slots'] if s['id']==data.item_id),None)
            if not slot:fail(400,'Question is outside the active section.')
            with connect(content_db,True) as c:x=resolve_item(c,r['exam'],slot['task'],slot['id'],{})
            if not x or x[0]['revision']!=slot['revision'] or ('stimulus_revision' in slot and slot['stimulus_revision']!=x[0].get('stimulus',{}).get('revision')):fail(409,'Question or stimulus changed.')
            answers=json.loads(r['answers'])
            if data.response is None:answers.pop(data.item_id,None)
            else:
                try:check_response(x[1],data.response,True)
                except ValueError as e:fail(400,str(e))
                answers[data.item_id]=data.response
            if int(time.time())>=r['deadline']:fail(409,'Time expired.')
            db.execute('UPDATE mock_attempts SET answers=? WHERE id=?',(json.dumps(answers),id));return {'saved':True}
    @app.put('/api/mock/attempts/{id}/flag')
    def flag(id:str,data:Flag,request:Request):
        u=auth(request,csrf=True)
        with connect(app_db) as db:
            db.execute('BEGIN IMMEDIATE');r=owned(db,id,u['id'])
            if r['state']!='active' or int(time.time())>=r['deadline']:fail(409,'Section closed or expired.')
            if data.item_id not in {pub['id'] for pub,_ in resolve(r,r['section_index'])}:fail(400,'Question is outside the active section.')
            flags=set(json.loads(r['flags']))
            if data.flagged:flags.add(data.item_id)
            else:flags.discard(data.item_id)
            if int(time.time())>=r['deadline']:fail(409,'Time expired.')
            db.execute('UPDATE mock_attempts SET flags=? WHERE id=?',(json.dumps(sorted(flags)),id))
            active_ids={slot['id'] for slot in json.loads(r['sections'])[r['section_index']]['slots']}
            return {'flags':sorted(flags & active_ids)}
    @app.post('/api/mock/attempts/{id}/finish-section')
    def finish(id:str,request:Request):
        u=auth(request,csrf=True)
        with connect(app_db) as db:
            db.execute('BEGIN IMMEDIATE');r=owned(db,id,u['id'])
            if r['state']=='abandoned':fail(409,'Mock abandoned.')
            if r['state']=='active':r=close_section(db,r,'expired' if int(time.time())>=r['deadline'] else 'submitted')
            return payload(r)
    @app.post('/api/mock/attempts/{id}/next')
    def next_section(id:str,request:Request):
        u=auth(request,csrf=True)
        with connect(app_db) as db:
            db.execute('BEGIN IMMEDIATE');r=owned(db,id,u['id'])
            if r['state']!='between':fail(409,'Finish the current section first.')
            index=r['section_index']+1;resolve(r,index);sec=json.loads(r['sections'])[index]
            db.execute("UPDATE mock_attempts SET state='active',section_index=?,deadline=? WHERE id=?",(index,int(time.time())+sec['seconds'],id));return payload(owned(db,id,u['id']))
    @app.post('/api/mock/attempts/{id}/abandon')
    def abandon(id:str,request:Request):
        u=auth(request,csrf=True)
        with connect(app_db) as db:
            db.execute('BEGIN IMMEDIATE');r=owned(db,id,u['id'])
            if r['state'] not in ('active','between'):fail(409,'Mock is closed.')
            db.execute("UPDATE mock_attempts SET state='abandoned',deadline=NULL,finished_at=? WHERE id=?",(int(time.time()),id));return {'ok':True}
