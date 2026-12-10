"""Original structured course; preview-only, revision-aware independent practice."""
import json,time
from fastapi import HTTPException, Request
from pydantic import BaseModel,ConfigDict,Field
from pydantic import StrictInt
from .core import connect
from .course_data import LESSONS
from .grammar_data import CHAPTERS, LEGACY_CHAPTERS
from .placement import estimate
from .glossary import for_lesson
from .scholarship_data import LESSONS as SCHOLARSHIP_LESSONS

LEVELS=('Pre-A1','A1','A2','B1','B2','C1','C2')
BY_ID={r['id']:r for r in LESSONS}
BY_TITLE={r['title']:r for r in LESSONS}
PLACEMENT_TITLES=('Present simple: routines','Articles: a, an, the','Present perfect: experience','Defining relative clauses','Mixed and inverted conditionals','Parallel structure','Everyday routines and time','Collocations: make, do, take','Academic word families','Register and tone','Hedging and precision','Collocations: make, do, take','Reading notices and signs','Reference and cohesion','Main idea and supporting details','Inference versus explicit evidence','Argument structure and counterclaims','Author tone and attitude','Listening for numbers and spelling','Announcements and changes','Listening for purpose','Following sequence and directions','Listening for paraphrases','Recognizing stance and implied meaning')
class Response(BaseModel):
    model_config=ConfigDict(extra='forbid')
    choices:list[StrictInt]
    revision:str=Field(max_length=64)

def mount(app,auth,app_db,mode):
    # Additive table, independent of legacy progress; existing DB schema version and old rows are unchanged.
    with connect(app_db) as db:
        db.execute('''CREATE TABLE IF NOT EXISTS course_progress(user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE, lesson_id TEXT NOT NULL, revision TEXT NOT NULL, attempts INTEGER NOT NULL, best INTEGER NOT NULL, last_choices TEXT NOT NULL, updated_at INTEGER NOT NULL, PRIMARY KEY(user_id,lesson_id,revision))''')
    def user(request,csrf=False):
        u=auth(request,csrf=csrf)
        if mode!='preview':raise HTTPException(403,'Expanded course is an original draft pending pedagogical approval.')
        return u
    def item(lesson_id):
        r=BY_ID.get(lesson_id)
        if not r:raise HTTPException(404,'Unknown course lesson')
        return r
    def progress(db,uid):
        return {x['lesson_id']:dict(x) for x in db.execute('SELECT lesson_id,revision,attempts,best,last_choices FROM course_progress WHERE user_id=?',(uid,)) if x['lesson_id'] in BY_ID and x['revision']==BY_ID[x['lesson_id']]['revision']}
    def card(r,p):
        return {**{k:r[k] for k in ('id','title','skill','level','prerequisite')},'chapter':r.get('chapter',LEGACY_CHAPTERS.get(r['id'])),'questions':len(r['questions']),'attempts':p.get('attempts',0),'best':p.get('best',0),'complete':p.get('best',-1)==len(r['questions']),'scholarship':r['id'].startswith('sch-')}
    def recommendations(db,uid,track,p):
        record=db.execute("SELECT items,answers FROM placement_attempts WHERE user_id=? AND mode=? AND state='finished'",(uid,mode)).fetchone()
        result=[];seen=set()
        def add(r,reason):
            if not r or r['id'] in seen or card(r,p.get(r['id'],{}))['complete']:return
            pre=BY_ID.get(r['prerequisite'])
            if pre and not card(pre,p.get(pre['id'],{}))['complete'] and pre['id'] not in seen:
                add(pre,'Prasyarat yang disarankan untuk '+r['title'])
            seen.add(r['id']);result.append({**card(r,p.get(r['id'],{})),'reason':reason})
        if record:
            items=json.loads(record['items']);answers=json.loads(record['answers']);scores=estimate(items,answers)
            for s in sorted(scores,key=lambda x:(x['level'] is None,x['correct']/max(1,x['total']))):
                for q in items:
                    if q['skill']!=s['skill'] or q['id'] not in answers or answers[q['id']]==q['key']:continue
                    try:t=PLACEMENT_TITLES[int(q['id'].split('-')[-1])-1]
                    except (IndexError,ValueError):continue
                    add(BY_TITLE[t],'Konsep terkait jawaban yang kurang tepat pada placement')
                tier={'foundation':'A1','development':'B1','extension':'B2',None:'A1'}[s['level']]
                candidates=[r for r in LESSONS if r['skill'].lower()==s['skill'] and r['level']==tier and not card(r,p.get(r['id'],{}))['complete']]
                if candidates:add(candidates[0],'Penguatan sesuai keterampilan dan estimasi awal')
        else:
            for skill in ('Grammar','Vocabulary','Reading','Listening'):
                candidates=[r for r in LESSONS if r['skill']==skill and r['level'] in ('Pre-A1','A1') and not card(r,p.get(r['id'],{}))['complete']]
                if candidates:add(candidates[0],'Titik awal sebelum placement; bukan estimasi kemampuan')
        for skill in ('Writing','Speaking','Pronunciation','Functional English',track):
            candidates=sorted([r for r in LESSONS if r['skill']==skill and not card(r,p.get(r['id'],{}))['complete']],key=lambda r:LEVELS.index(r['level']))
            if candidates:add(candidates[0],'Latihan tambahan atau jalur tujuan; bukan skor kemampuan')
        if not result:
            for r in sorted(LESSONS,key=lambda r:LEVELS.index(r['level'])):
                if not card(r,p.get(r['id'],{}))['complete']:add(r,'Materi lanjutan yang belum diselesaikan');break
        return result[:18]
    def scholarship_status(db,uid,track,p):
        # Counts refer to distinct original teaching lessons, not official test scores.
        selected=track if track in ('IELTS','TOEFL') else None
        groups={k:[] for k in ('Vocabulary','Reading','Listening','Writing','Speaking','Scholarship','TOEFL','IELTS')}
        for r in SCHOLARSHIP_LESSONS:
            groups[r['skill']].append(r)
        evidence=[]
        for skill,rows in groups.items():
            if selected and skill in ('IELTS','TOEFL') and skill!=selected:continue
            done=[r for r in rows if card(r,p.get(r['id'],{}))['complete']]
            tried=[r for r in rows if p.get(r['id'],{}).get('attempts',0)>0]
            evidence.append({'skill':skill,'total':len(rows),'attempted':len(tried),'complete':len(done),'best_correct':sum(p.get(r['id'],{}).get('best',0) for r in rows),'question_total':sum(len(r['questions']) for r in rows)})
        ordered=[];seen=set()
        def add_target(r,reason):
            if not r or r['id'] in seen or card(r,p.get(r['id'],{}))['complete']:return
            seen.add(r['id'])
            pre=BY_ID.get(r['prerequisite'])
            if pre:add_target(pre,'Prasyarat sebelum '+r['title'])
            ordered.append({**card(r,p.get(r['id'],{})),'reason':reason})
        # Existing placement results guide which skills receive earlier practice.
        record=db.execute("SELECT items,answers FROM placement_attempts WHERE user_id=? AND mode=? AND state='finished'",(uid,mode)).fetchone()
        scores={}
        if record:
            for row in estimate(json.loads(record['items']),json.loads(record['answers'])):
                if row['level'] is not None:scores[row['skill'].title()]=row['correct']/max(row['total'],1)
        for group in sorted(evidence,key=lambda x:(x['skill'] not in scores,scores.get(x['skill'],0),x['complete']/max(1,x['total']))):
            rows=groups[group['skill']]
            rows=sorted(rows,key=lambda r:(p.get(r['id'],{}).get('attempts',0)==0, p.get(r['id'],{}).get('best',0)/max(1,len(r['questions']))))
            first=next((r for r in rows if not card(r,p.get(r['id'],{}))['complete']),None)
            if first:add_target(first,'Penguatan berdasarkan placement dan progres latihan; bukan estimasi skor')
        return {'target':selected,'goals':{'IELTS':'7.5+','TOEFL':'5.5+'},'evidence':evidence,'recommended':ordered[:18],'official_score_estimate':None,'writing_speaking_evaluation':'self_review_only','calibrated':False}
    @app.get('/api/course')
    def index(request:Request):
        u=user(request)
        with connect(app_db) as db:
            p=progress(db,u['id']);rec=recommendations(db,u['id'],u['track'],p);scholarship=scholarship_status(db,u['id'],u['track'],p)
        return {'items':[card(r,p.get(r['id'],{})) for r in LESSONS],'recommended':rec,'levels':LEVELS,'chapters':CHAPTERS,'status':'draft_preview','scholarship':scholarship}
    @app.get('/api/course/{lesson_id}')
    def detail(lesson_id:str,request:Request):
        u=user(request);r=item(lesson_id)
        with connect(app_db) as db:p=progress(db,u['id']).get(lesson_id,{})
        return {**{k:v for k,v in r.items() if k!='questions'},'questions':[{k:q[k] for k in ('stem','options')} for q in r['questions']],'progress':card(r,p),'glossary':for_lesson(r),'prerequisite_title':BY_ID[r['prerequisite']]['title'] if r['prerequisite'] else None}
    @app.post('/api/course/{lesson_id}/submit')
    def submit(lesson_id:str,data:Response,request:Request):
        u=user(request,True);r=item(lesson_id)
        if data.revision!=r['revision']:raise HTTPException(409,'Lesson changed; reload it before submitting.')
        if len(data.choices)!=len(r['questions']) or any(not 0<=c<4 for c in data.choices):raise HTTPException(422,'Select one answer for each question.')
        results=[{'correct':c==q['key'],'selected':q['options'][c],'answer':q['options'][q['key']],'explanation':q['explanation']} for c,q in zip(data.choices,r['questions'])];score=sum(x['correct'] for x in results)
        with connect(app_db) as db:
            db.execute('''INSERT INTO course_progress VALUES(?,?,?,?,?,?,?) ON CONFLICT(user_id,lesson_id,revision) DO UPDATE SET attempts=attempts+1,best=max(best,excluded.best),last_choices=excluded.last_choices,updated_at=excluded.updated_at''',(u['id'],lesson_id,r['revision'],1,score,json.dumps(data.choices),int(time.time())))
            p=progress(db,u['id'])[lesson_id]
        return {'score':score,'total':len(results),'results':results,'progress':card(r,p)}
