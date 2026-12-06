"""Interpretable formative analytics and spaced repetition, never official proficiency estimates."""
import json,time,re,math
from collections import Counter,defaultdict
from fastapi import Request,HTTPException
from pydantic import BaseModel,ConfigDict,Field
from typing import Literal
from .core import connect
from .catalog import safe_item
SKILLS=('grammar','vocabulary','reading','listening','writing','speaking')

def formative(t,value):
    words=re.findall(r"\b[\w]+(?:['’\-][\w]+)*\b",value,flags=re.UNICODE)
    if t=='speaking':return {'kind':'notes_only','word_count':len(words),'observations':['These are reflection notes, not a speech transcript.','Review the recording locally for clarity, pacing and pronunciation. No microphone data was analysed.']}
    sentences=[x for x in re.split(r'[.!?]+(?:\s|$)',value.strip()) if x.strip()]
    paragraphs=[p for p in re.split(r'\n\s*\n|\n',value.strip()) if p.strip()]
    counts=Counter(w.casefold() for w in words)
    obs=['Review whether each main point directly answers the prompt and is supported by evidence.','Check punctuation, agreement and word choice manually; these counts do not detect grammar errors.']
    if len(sentences)<=1 and len(words)>35:obs.append('A long response with only one detected sentence: check sentence boundaries.')
    if len(paragraphs)==1 and len(words)>=120:obs.append('Consider dividing a long response into paragraphs with a clear purpose.')
    return {'kind':'text_diagnostics','word_count':len(words),'sentences_approx':len(sentences),'paragraphs_approx':len(paragraphs),'distinct_words':len(counts),'observations':obs}

class Review(BaseModel):
    model_config=ConfigDict(extra='forbid')
    item_id:str=Field(min_length=1,max_length=160)
    revision:str=Field(min_length=64,max_length=64)
    rating:Literal['again','hard','good','easy']

def next_interval(previous,rating):
    if rating=='again':return 0,600
    days=max(1,previous)
    n={'hard':max(1,math.ceil(days*1.2)), 'good':max(1,days*2 if previous else 1), 'easy':max(3,days*3)}[rating]
    return min(180,n),min(180,n)*86400

def collect_evidence(db,uid,mode):
    """Collect only submitted results; latest evidence per item/revision is selected downstream."""
    events=[]
    for r in db.execute('SELECT item_id,fingerprint,correct,created_at FROM attempts WHERE user_id=? AND mode=? ORDER BY created_at,id',(uid,mode)):
        events.append((r['item_id'],r['fingerprint'],bool(r['correct']),r['created_at'],'legacy'))
    for r in db.execute('SELECT item_id,revision,result,updated_at FROM learning_sessions WHERE user_id=? AND mode=? AND submitted=1 ORDER BY updated_at,rowid',(uid,mode)):
        result=json.loads(r['result']);events.append((r['item_id'],r['revision'],result.get('correct'),r['updated_at'],'learning'))
    for table in ('toefl_attempts','ielts_attempts','toeic_attempts'):
        for r in db.execute(f"SELECT slots,feedback,finished_at FROM {table} WHERE user_id=? AND mode=? AND state='finished' ORDER BY finished_at,rowid",(uid,mode)):
            fb=json.loads(r['feedback']);events.extend((s['id'],s['revision'],fb[s['id']].get('correct'),r['finished_at'],table) for s in json.loads(r['slots']) if s['id'] in fb and not fb[s['id']].get('unanswered'))
    for r in db.execute("SELECT sections,results,finished_at FROM mock_attempts WHERE user_id=? AND mode=? AND state='finished' ORDER BY finished_at,rowid",(uid,mode)):
        for sec,res in zip(json.loads(r['sections']),json.loads(r['results'])):
            fb=res['feedback'];events.extend((s['id'],s['revision'],fb[s['id']].get('correct'),r['finished_at'],'mock') for s in sec['slots'] if s['id'] in fb and not fb[s['id']].get('unanswered'))
    return events

def mount(app,auth,catalog,content_db,app_db,mode):
    @app.get('/api/intelligence/dashboard')
    def dashboard(request:Request):
        u=auth(request);uid=u['id'];now=int(time.time())
        with connect(app_db) as db:
            events=collect_evidence(db,uid,mode)
            cards=db.execute('SELECT * FROM repetition_cards WHERE user_id=? AND mode=? ORDER BY due_at,item_id',(uid,mode)).fetchall()
        # live revision/rights filter, including dependencies. No persisted stale estimates.
        latest={};totals=Counter();daily=defaultdict(lambda:[0,0]);available={}
        with connect(content_db,True) as db:
            for r in catalog.rows(db):
                if r['kind'] not in ('exercise','question','lesson','vocabulary','sentence','collocation','idiom','phrasal_verb','confused_word','verb_form'):continue
                p=safe_item(r,mode)
                sid=p['payload'].get('stimulus_id')
                if sid and not catalog.get_row(db,sid):continue
                available[p['id']]=p
        for id,rev,correct,at,source in sorted(events,key=lambda x:(x[3],x[4])):
            p=available.get(id)
            if not p or p['revision']!=rev:continue
            if correct is not None:
                totals[p['skill']]+=1
                day=time.strftime('%Y-%m-%d',time.gmtime(at));daily[day][0]+=int(correct);daily[day][1]+=1
            latest[id]=(correct,at)
        skills=[]
        for skill in SKILLS:
            results=[v[0] for id,v in latest.items() if available[id]['skill']==skill and v[0] is not None];n=len(results);k=sum(results)
            skills.append(dict(skill=skill,unique_items=n,correct=k,attempts=totals[skill],accuracy=round(100*k/n,1) if n else None,mastery_estimate=round(100*(k+1)/(n+2),1) if n else None,evidence='none' if n==0 else 'limited' if n<5 else 'practice evidence',subjective_submissions=sum(1 for id,v in latest.items() if available[id]['skill']==skill and v[0] is None)))
        valid_cards=[]
        for r in cards:
            p=available.get(r['item_id'])
            if p and p['revision']==r['revision']:
                valid_cards.append(dict(item_id=p['id'],title=p['payload'].get('title') or p['payload'].get('stem') or p['payload'].get('word') or p['id'],revision=p['revision'],due_at=r['due_at'],interval_days=r['interval_days'],reviews=r['reviews'],rating=r['rating']))
        # Recommend diverse skills with insufficient evidence or low observed accuracy; no model training claims.
        priority=sorted(skills,key=lambda s:(s['unique_items']>=3,s['mastery_estimate'] if s['mastery_estimate'] is not None else 50,s['unique_items'],s['skill']))
        rec=[]
        for s in priority:
            pool=[p for p in available.values() if p['kind']=='exercise' and p['skill']==s['skill'] and p['exam_scope'] in ('shared',u['track']) and (p['id'] not in latest or latest[p['id']][0] is False)]
            preferred='development' if s['unique_items']>=5 and s['accuracy']>=80 else 'foundation'
            pool.sort(key=lambda p:(0 if p['id'] in latest else 1,p['payload'].get('level')!=preferred,p['id'].startswith('p7-'),p['id']))
            for p in pool:
                sid=p['payload'].get('stimulus_id')
                if sid:
                    linked=catalog.get(sid)
                    if not linked or (linked['kind']=='transcript' and not catalog.media(sid)):continue
                rec.append(dict(item_id=p['id'],title=p['payload']['title'],skill=s['skill'],reason='Retry an incorrect response' if p['id'] in latest else 'Collect more evidence' if s['unique_items']<3 else 'Practise this skill',revision=p['revision'],instructional_level=p['payload'].get('level'),preferred_level=preferred));break
        return dict(skills=skills,recommendations=rec,repetition=valid_cards[:100],due_count=sum(r['due_at']<=now for r in valid_cards),server_now=now,trend=[dict(date=d,correct=v[0],total=v[1]) for d,v in sorted(daily.items())[-30:]],official_score=False,model='Latest distinct item accuracy; Beta(1,1) smoothing; not calibrated proficiency. Unanswered timed items excluded from learning evidence.')
    @app.post('/api/intelligence/review')
    def review(data:Review,request:Request):
        u=auth(request,csrf=True);p=catalog.get(data.item_id)
        if not p or p['kind'] not in ('exercise','question','lesson','vocabulary','sentence','collocation','idiom','phrasal_verb','confused_word','verb_form'):raise HTTPException(404,'Review item unavailable.')
        if p['revision']!=data.revision:raise HTTPException(409,'Content revised; reload item.')
        now=int(time.time())
        with connect(app_db) as db:
            db.execute('BEGIN IMMEDIATE');old=db.execute('SELECT * FROM repetition_cards WHERE user_id=? AND mode=? AND item_id=?',(u['id'],mode,p['id'])).fetchone()
            if old and old['revision']==p['revision'] and old['due_at']>now:raise HTTPException(409,'This item is not due yet.')
            valid=old and old['revision']==p['revision'];days,delay=next_interval(old['interval_days'] if valid else 0,data.rating);reviews=(old['reviews'] if valid else 0)+1
            db.execute('INSERT INTO repetition_cards VALUES(?,?,?,?,?,?,?,?) ON CONFLICT(user_id,mode,item_id) DO UPDATE SET revision=excluded.revision,due_at=excluded.due_at,interval_days=excluded.interval_days,reviews=excluded.reviews,rating=excluded.rating',(u['id'],mode,p['id'],p['revision'],now+delay,days,reviews,data.rating))
        return dict(due_at=now+delay,interval_days=days,reviews=reviews,rating=data.rating)
    @app.delete('/api/intelligence/review/{item_id}')
    def remove(item_id:str,request:Request):
        u=auth(request,csrf=True)
        with connect(app_db) as db:db.execute('DELETE FROM repetition_cards WHERE user_id=? AND mode=? AND item_id=?',(u['id'],mode,item_id))
        return {'ok':True}
