"""Local, uncalibrated placement screening and revision-aware learning path."""
import json,time,random
from fastapi import Request,HTTPException
from pydantic import BaseModel,ConfigDict,Field
from pydantic import conint
from .core import connect
from .catalog import safe_item
from .intelligence import collect_evidence
SKILLS=('grammar','vocabulary','reading','listening')
LEVELS=('foundation','development','extension')
# Original screening prompts, independent of the practice bank except the reused listening recordings.
# Skill, tier, lesson, prompt, choices, key, rationale, optional passage/audio.
ROWS=[
('grammar',0,'lesson-001','My sister ___ at a hospital.',['work','works','working','are working'],1,'A third-person singular subject takes works in the present simple.'),
('grammar',0,'lesson-003','I bought ___ umbrella this morning.',['a','an','many','several'],1,'Umbrella begins with a vowel sound; use an for one indefinite item.'),
('grammar',1,'lesson-002','I ___ this book twice since January.',['read yesterday','have read','am reading','had read before January'],1,'Since January links past experience to the present.'),
('grammar',1,'lesson-011','The colleague ___ desk is by the door is on leave.',['who','which','whose','whom'],2,'Whose shows possession: the desk belongs to the colleague.'),
('grammar',2,'p3-006','Had I known about the cancellation, I ___ the journey.',['would not have made','will not make','do not make','would not making'],0,'The inverted past-perfect condition needs would have + past participle for a past counterfactual.'),
('grammar',2,'lesson-014','Choose the parallel list: The job requires planning, communicating, and ___.',['to report','reports','reporting','reported'],2,'Use the same -ing form as planning and communicating.'),
('vocabulary',0,'lesson-019','The room was tiny. There was hardly space for a chair. Tiny means ___.',['very quiet','very small','very bright','very warm'],1,'Hardly any space indicates very small.'),
('vocabulary',0,'lesson-018','Which phrase is natural in standard English?',['do a decision','make a decision','take a homework','give a homework'],1,'Make a decision is a common collocation.'),
('vocabulary',1,'lesson-004','Her clear ___ helped us understand the problem.',['explain','explanatory','explanation','explained'],2,'The possessive her and adjective clear precede a noun.'),
('vocabulary',1,'p3-016','In a formal email, which phrase best requests more information politely?',['Tell me everything now.','I would appreciate further details.','What is up with this?','Give me the stuff.'],1,'I would appreciate further details is polite and appropriate for formal writing.'),
('vocabulary',2,'lesson-019','The evidence is inconclusive; no firm finding can be drawn yet. Inconclusive means ___.',['irrelevant to the topic','deliberately false','not sufficient to establish a conclusion','accepted without question'],2,'The second clause says that no firm conclusion is possible.'),
('vocabulary',2,'lesson-018','The researchers ___ a distinction between correlation and causation.',['draw','build up','perform','assemble'],0,'Draw a distinction is the conventional collocation.'),
('reading',0,'lesson-023','When does the store close on Saturday?',['5 pm','6 pm','8 pm','Noon'],0,'The notice gives Saturday closing time as 5 pm.','The store closes at 8 pm on weekdays and 5 pm on Saturdays. It is closed on Sundays.'),
('reading',0,'lesson-022','What does “it” refer to?',['the rain','the garden','the umbrella','the shelf'],2,'It refers to the umbrella, the object Maya put by the door.','Maya took her umbrella from the shelf. She put it by the door before leaving.'),
('reading',1,'lesson-005','What is the main idea?',['All books should be digital.','A library is testing longer opening hours.','Students no longer use libraries.','The trial has already ended.'],1,'The passage describes a trial of extended hours and how it will be evaluated.','A university library will stay open two hours longer for one month. Staff will count visitors after 8 pm before deciding whether to keep the new hours.'),
('reading',1,'lesson-021','What can reasonably be inferred?',['The new route is always faster.','The driver has quit.','The old route may take longer during repairs.','The repair is already complete.'],2,'The advice to allow extra time suggests delays on the old route.','Road repairs start Monday. Passengers on the old bus route are advised to allow an extra twenty minutes; the alternative route is unchanged.'),
('reading',2,'p3-028','Which conclusion is supported?',['The app caused every improvement.','The app users improved, but causation is not established.','The app is ineffective for everyone.','The study randomly assigned participants.'],1,'Self-selection means other differences may explain the observed improvement.','Students who volunteered to use a vocabulary app improved more than those who did not. Participants chose their own group, and prior study habits were not measured.'),
('reading',2,'lesson-024','What is the author’s main purpose?',['To recommend banning all sensors','To explain why a measurement needs careful interpretation','To advertise a particular sensor','To prove the city has no traffic'],1,'The author points out a limitation of the measurement, not a definitive conclusion.','A roadside sensor recorded fewer vehicles in June. Yet roadworks diverted traffic to nearby streets. The lower count should not be treated as evidence of a citywide reduction without additional measurements.'),
('listening',0,'lesson-025','What is the new start time?',['10:00','10:30','11:00','11:30'],1,'The workshop has moved from ten to ten thirty.',None,'transcript-001'),
('listening',0,'lesson-006','Which group does the caller request?',['Monday','Tuesday','Wednesday','Friday'],2,'Monday is full; the caller requests Wednesday.',None,'transcript-002'),
('listening',1,'p3-035','Why has the delivery date changed?',['A warehouse delay','A payment error','A customer cancellation','A wrong address'],0,'The shipping department mentions a warehouse delay.',None,'transcript-003'),
('listening',1,'p3-042','What should attendees do before coming?',['Print a ticket','Download a worksheet','Call the station','Pay a fee'],1,'The tutor asks attendees to download the worksheet.',None,'transcript-007'),
('listening',2,'p3-042','What is the reason for the new arrangement?',['A new ticket price','A timetable revision','A platform closure','A train cancellation'],1,'The station office explicitly mentions a timetable revision.',None,'transcript-015'),
('listening',2,'p3-042','What is the main purpose of the message?',['To advertise forklift training','To explain how to collect an order','To cancel all deliveries','To request payment for a service'],1,'The clerk gives the collection time, location and required reference.',None,'transcript-022'),
]

def bank():
    items=[]
    # Balanced, non-cyclic fixed form; old attempts retain the stored order and keys.
    positions=[0]*6+[1]*5+[2]*6+[3]*6
    random.Random('EnglishPro placement v2 fixed form').shuffle(positions)
    positions.insert(0,1)
    for i,r in enumerate(ROWS):
        options=list(r[4]);correct=options.pop(r[5]);key=positions[i];options.insert(key,correct)
        items.append(dict(id=f'pl-{i+1:02}',skill=r[0],tier=LEVELS[r[1]],lesson=r[2],prompt=r[3],options=options,key=key,explanation=r[6],passage=r[7] if len(r)>7 else None,audio=r[8] if len(r)>8 else None))
    return items

def estimate(items,answers):
    results=[]
    for skill in SKILLS:
        group=[q for q in items if q['skill']==skill]
        answered=sum(q['id'] in answers for q in group);correct=sum(answers.get(q['id'])==q['key'] for q in group)
        by=[sum(answers.get(q['id'])==q['key'] for q in group if q['tier']==t) for t in LEVELS]
        level=None if answered<4 else 'extension' if by[0]==2 and by[1]==2 and by[2]>=1 else 'development' if by[0]>=1 and correct>=4 else 'foundation'
        results.append(dict(skill=skill,answered=answered,total=len(group),correct=correct,level=level,tiers=by))
    return results

class Answer(BaseModel):
    model_config=ConfigDict(extra='forbid')
    item_id:str=Field(max_length=20)
    choice:conint(strict=True,ge=0,le=3)

class Empty(BaseModel):
    model_config=ConfigDict(extra='forbid')

def mount(app,auth,catalog,content_db,app_db,mode):
    def record(db,uid):return db.execute('SELECT * FROM placement_attempts WHERE user_id=? AND mode=?',(uid,mode)).fetchone()
    def public(r):
        if not r:return {'state':'new','total':len(ROWS)}
        items=json.loads(r['items']);answers=json.loads(r['answers']);finished=r['state']=='finished'
        return {'state':r['state'],'total':len(items),'answers':answers,'items':[dict({k:v for k,v in q.items() if k not in ('key','explanation','lesson')},**({'key':q['key'],'explanation':q['explanation'],'lesson':q['lesson']} if finished else {})) for q in items], 'skills':estimate(items,answers) if finished else None}
    def availability():
        if mode!='preview':raise HTTPException(403,'Placement screening is not independently approved yet.')
    @app.get('/api/placement')
    def status(request:Request):
        u=auth(request)
        if mode!='preview':return {'state':'unavailable'}
        with connect(app_db) as db:return public(record(db,u['id']))
    @app.post('/api/placement/start')
    def start(data:Empty,request:Request):
        u=auth(request,csrf=True);availability()
        with connect(app_db) as db:
            db.execute('BEGIN IMMEDIATE');r=record(db,u['id'])
            if not r:
                items=bank()
                for q in items:
                    if q['audio'] and not catalog.media(q['audio']):raise HTTPException(409,'Listening media unavailable; restore application audio first.')
                db.execute('INSERT INTO placement_attempts VALUES(?,?,?,?,?,?,?)',(u['id'],mode,'active',json.dumps(items), '{}',int(time.time()),None));r=record(db,u['id'])
            return public(r)
    @app.post('/api/placement/answer')
    def answer(data:Answer,request:Request):
        u=auth(request,csrf=True);availability()
        with connect(app_db) as db:
            db.execute('BEGIN IMMEDIATE');r=record(db,u['id'])
            if not r or r['state']!='active':raise HTTPException(409,'No active screening.')
            if not any(q['id']==data.item_id for q in json.loads(r['items'])):raise HTTPException(404,'Unknown screening item.')
            answers=json.loads(r['answers']);answers[data.item_id]=data.choice;db.execute('UPDATE placement_attempts SET answers=? WHERE user_id=? AND mode=?',(json.dumps(answers),u['id'],mode));return {'ok':True,'answered':len(answers)}
    @app.post('/api/placement/finish')
    def finish(data:Empty,request:Request):
        u=auth(request,csrf=True);availability()
        with connect(app_db) as db:
            db.execute('BEGIN IMMEDIATE');r=record(db,u['id'])
            if not r:raise HTTPException(409,'No screening.')
            if r['state']=='active':db.execute("UPDATE placement_attempts SET state='finished',finished_at=? WHERE user_id=? AND mode=?",(int(time.time()),u['id'],mode))
            return public(record(db,u['id']))
    @app.get('/api/placement/path')
    def path(request:Request):
        u=auth(request);availability()
        with connect(app_db) as db:
            r=record(db,u['id']);events=collect_evidence(db,u['id'],mode);progress={x['item_id']:x['fingerprint'] for x in db.execute('SELECT item_id,fingerprint FROM progress WHERE user_id=? AND mode=? AND completed=1',(u['id'],mode))}
        if not r or r['state']!='finished':return {'state':'screening_required'}
        items=json.loads(r['items']);answers=json.loads(r['answers']);scores=estimate(items,answers)
        with connect(content_db,True) as db:
            avail={x['id']:safe_item(x,mode) for x in catalog.rows(db) if x['kind'] in ('lesson','exercise')}
        latest={}
        for id,rev,correct,at,source in sorted(events,key=lambda x:(x[3],x[4])):
            if id in avail and avail[id]['revision']==rev:latest[id]=correct
        groups=[]
        for s in sorted(scores,key=lambda x:(x['level'] is None,x['correct']/max(1,x['total']),x['skill']))+ [dict(skill='writing',level=None,correct=None,total=0,answered=0),dict(skill='speaking',level=None,correct=None,total=0,answered=0)]:
            skill=s['skill'];missed=list(dict.fromkeys(q['lesson'] for q in items if q['skill']==skill and q['id'] in answers and answers[q['id']]!=q['key']))
            candidates=[p for p in avail.values() if p['skill']==skill and p['exam_scope'] in ('shared',u['track'])]
            level='foundation' if not s['level'] else s['level'];order={'foundation':('foundation','development','extension'),'development':('development','foundation','extension'),'extension':('extension','development','foundation')}[level]
            def rank(p):
                v=p['payload'].get('level','foundation');return order.index(v) if v in order else 3
            lessons=sorted([p for p in candidates if p['kind']=='lesson'],key=lambda p:(progress.get(p['id'])==p['revision'],p['id'] not in missed,rank(p),p['exam_scope']!='shared',p['id']))[:3]
            exercises=sorted([p for p in candidates if p['kind']=='exercise'],key=lambda p:(p['id'] in latest and latest[p['id']] is not False,rank(p),p['exam_scope']!='shared',p['id']))
            selected=[]
            for p in exercises:
                if p['payload'].get('stimulus_id'):
                    sid=p['payload']['stimulus_id'];linked=catalog.get(sid)
                    if not linked or (linked['kind']=='transcript' and not catalog.media(sid)):continue
                selected.append(p)
                if len(selected)>=2:break
            def entry(p):return dict(id=p['id'],kind=p['kind'],title=p['payload'].get('title') or p['id'],done=(progress.get(p['id'])==p['revision']) if p['kind']=='lesson' else (p['id'] in latest and latest[p['id']] is not False),reason='Konsep yang belum tepat pada screening' if p['id'] in missed else 'Latihan ulang' if latest.get(p['id']) is False else 'Materi sesuai keterampilan dan tahap belajar')
            groups.append(dict(**s,items=[entry(p) for p in lessons+selected],practice_count=sum(1 for p in candidates if p['id'] in latest and latest[p['id']] is not None)))
        return dict(state='ready',track=u['track'],groups=groups,model='Rule-based screening; not calibrated CEFR or exam score')
