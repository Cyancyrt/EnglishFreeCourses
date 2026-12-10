"""Evidence-based score reporting, not an official score service.
No calibrated model is shipped. Only matching form/section evidence can be scored by an
operator-supplied empirical model. Self-reported benchmarks are never used to train it.
"""
import hashlib,json,math,time,datetime
from pathlib import Path
from decimal import Decimal,ROUND_HALF_UP
from fastapi import Request,HTTPException
from pydantic import BaseModel,ConfigDict,Field
from typing import Any
from .core import ROOT,connect
SKILLS=('reading','listening','writing','speaking')
TARGETS={'ielts':(7.5,7.0),'toefl':(5.5,5.0)}
SOURCES=[{'name':'IELTS official scoring','url':'https://ielts.org/take-a-test/your-results/ielts-scoring-in-detail'},{'name':'IELTS Academic official practice','url':'https://ielts.org/take-a-test/preparation-resources/sample-test-questions/academic-test'},{'name':'British Council IELTS Ready','url':'https://takeielts.britishcouncil.org/prepare/ielts-ready'},{'name':'ETS TOEFL TestReady','url':'https://testready.ets.org/'},{'name':'ETS 2026 test structure','url':'https://www.ets.org/toefl/test-takers/ibt/about/content.html'},{'name':'ETS research RM-15-09','url':'https://www.ets.org/research/policy_research_reports/publications/report/2015/jvgm.html'}]
def form_hash(sections):
    return hashlib.sha256(json.dumps([{'id':s['id'],'seconds':s['seconds'],'slots':s['slots']} for s in sections],sort_keys=True,separators=(',',':')).encode()).hexdigest()
def exposure_hash(sections):
    # A revised stimulus or timer must not hide previous item exposure. Routing paths share a router.
    return hashlib.sha256(json.dumps(sorted(s['id'] for sec in sections for s in sec['slots'])).encode()).hexdigest()
def rounded_band(value):return float((Decimal(str(value))*2).quantize(Decimal('1'),rounding=ROUND_HALF_UP)/2)
def band_ok(exam,v):return type(v) in (int,float) and math.isfinite(v) and (0 if exam=='ielts' else 1)<=v<=(9 if exam=='ielts' else 6) and v*2==int(v*2)
def raw_reference(skill,raw):
    # Published typical anchor values, not a definitive conversion table. No extrapolation.
    if skill not in ('reading','listening') or type(raw)!=int or not 0<=raw<=40:raise ValueError('Use 0–40 marks in a complete official IELTS Academic section.')
    anchors=[(15 if skill=='reading' else 16,5),(23,6),(30,7),(35,8)]
    for n,b in anchors:
        if raw==n:return f'around {b:.1f}'
    if raw<anchors[0][0]:return 'below typical band 5 anchor'
    if raw>anchors[-1][0]:return 'above typical band 8 anchor'
    for (a,x),(b,y) in zip(anchors,anchors[1:]):
        if a<raw<b:return f'between typical {x:.1f} and {y:.1f} anchors'
    raise AssertionError

def points(p,v):
    """Diagnostic per-response marks. Preserve legacy all-or-nothing item accuracy."""
    t=p['exercise_type']
    if t in ('essay','speaking'):return 0,0
    if t=='matching':return sum(a==b for a,b in zip(v or [],p['key'])),len(p['key'])
    if t=='multi_select':return len(set(v or []) & set(p['key'])),len(p['key'])
    if v is None:return 0,1
    from .learning import check_response
    return int(check_response(p,v,True)['correct'] is True),1

def model_prediction(model,exam,profile,fhash,section,raw,maximum,mode):
    """Fail closed: thresholds are project policy, not official psychometric standards."""
    try:
        if model.get('schema')!=1 or model.get('status')!='eligible_for_review' or model.get('exam')!=exam or model.get('profile')!=profile or model.get('form_hash')!=fhash or model.get('section')!=section or model.get('mode')!=mode or model.get('maximum')!=maximum or section not in ('reading','listening'):return None
        if type(maximum)!=int or maximum<=0 or type(raw)!=int or not 0<=raw<=maximum:return None
        metrics=model['metrics'];n=model['counts'];slope=model['slope'];intercept=model['intercept'];radius=model['radius']
        if n['train']<60 or n['calibration']<30 or n['test']<30 or not all(math.isfinite(float(v)) for v in (slope,intercept,radius,metrics['mae'],metrics['baseline_mae'],metrics['coverage'])):return None
        if not 0<=metrics['mae']<=.5 or metrics['mae']>=metrics['baseline_mae'] or not .85<=metrics['coverage']<=1 or not 0<=radius<=1.5 or slope<0:return None
        fraction=raw/maximum
        if not model['train_min']<=fraction<=model['train_max']:return None
        low,high=(0,9) if exam=='ielts' else (1,6)
        clamp=lambda x:max(low,min(high,x))
        estimate=clamp(intercept+slope*fraction)
        return {'estimate':rounded_band(estimate),'lower':max(low,math.floor(clamp(estimate-radius)*2)/2),'upper':min(high,math.ceil(clamp(estimate+radius)*2)/2),'heldout_mae':metrics['mae'],'heldout_coverage':metrics['coverage'],'n_test':n['test'],'status':'research_estimate','notice':'Experimental estimate from externally reviewed paired data. Not an official score, not a guarantee. Interval is empirical and may not generalize.'}
    except (KeyError,TypeError,ValueError,OverflowError):return None

def estimates(exam,profile,fhash,sections,mode):
    # Explicit operator opt-in by installing a reviewed model JSON in runtime. Never supplied by default.
    path=ROOT/'runtime'/'reviewed_exam_models.json'
    try:
        if not path.is_file() or path.stat().st_size>1_000_000:return []
        models=json.loads(path.read_text())
        if not isinstance(models,list):return []
    except (OSError,ValueError):return []
    results=[]
    for s in sections:
        if s.get('answered')!=s.get('items') or s.get('subjective_total')!=0:continue
        for m in models:
            if not isinstance(m,dict):continue
            pred=model_prediction(m,exam,profile,fhash,s['section'],s.get('diagnostic_points'),s.get('diagnostic_max'),mode)
            if pred:results.append({'section':s['section'],**pred});break
    return results

class Benchmark(BaseModel):
    model_config=ConfigDict(extra='forbid')
    exam:str=Field(max_length=12);source:str=Field(max_length=30);date:str=Field(max_length=10);scores:Any
    attempt_id:str|None=Field(default=None,max_length=40)

def mount(app,auth,app_db,mode):
    with connect(app_db) as db:
        db.execute('CREATE TABLE IF NOT EXISTS exam_benchmarks(id INTEGER PRIMARY KEY,user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,mode TEXT NOT NULL,exam TEXT NOT NULL,source TEXT NOT NULL,date TEXT NOT NULL,scores TEXT NOT NULL,attempt_id TEXT,created_at INTEGER NOT NULL)')
        db.execute('CREATE INDEX IF NOT EXISTS exam_benchmarks_user ON exam_benchmarks(user_id,mode,created_at)')
    @app.get('/api/exam-readiness')
    def readiness(request:Request):
        u=auth(request);out=[]
        with connect(app_db) as db:
            rows=db.execute('SELECT id,exam,source,date,scores,attempt_id FROM exam_benchmarks WHERE user_id=? AND mode=? ORDER BY date DESC,id DESC LIMIT 50',(u['id'],mode)).fetchall()
            mocks=db.execute("SELECT id,exam,profile,finished_at,sections,results FROM mock_attempts WHERE user_id=? AND mode=? AND state='finished' AND ((exam='ielts' AND profile IN ('academic','academic-reading-b')) OR (exam='toefl' AND profile IN ('ibt-2026','ibt-reading-routing'))) ORDER BY finished_at DESC,rowid DESC LIMIT 50",(u['id'],mode)).fetchall()
            first={}
            for h in db.execute("SELECT id,profile,sections FROM mock_attempts WHERE user_id=? AND mode=? ORDER BY started_at,rowid",(u['id'],mode)):
                first.setdefault(exposure_hash(json.loads(h['sections'])[:1] if h['profile']=='ibt-reading-routing' else json.loads(h['sections'])),h['id'])
            for r in reversed(mocks):
                secs=json.loads(r['sections']);fhash=form_hash(secs);results=json.loads(r['results']);repeat=first.get(exposure_hash(secs[:1] if r['profile']=='ibt-reading-routing' else secs))!=r['id']
                summary=[{k:v for k,v in x.items() if k not in ('feedback','tasks')} for x in results]
                for s,sec in zip(summary,secs):s['items']=len(sec['slots'])
                out.append(dict(id=r['id'],exam=r['exam'],profile=r['profile'],finished_at=r['finished_at'],form_hash=fhash,repeated=repeat,sections=summary,estimates=[] if repeat or r['profile']=='ibt-reading-routing' else estimates(r['exam'],r['profile'],fhash,summary,mode)))
        benchmarks=[]
        for r in rows:
            x=dict(r);x['scores']=json.loads(x['scores']);scores=x['scores'];x['overall']=rounded_band(sum(scores.values())/4) if set(scores)==set(SKILLS) else None;target,minimum=TARGETS[x['exam']];x['meets_study_target']=x['overall'] is not None and x['overall']>=target and min(scores.values())>=minimum;benchmarks.append(x)
        return {'mocks':list(reversed(out)),'benchmarks':benchmarks,'sources':SOURCES,'targets':TARGETS,'notice':'Mock EnglishPro tidak setara dengan tes resmi. Benchmark adalah skor yang dimasukkan pengguna sendiri, bukan hasil terverifikasi. Prediksi hanya tersedia bila data kalibrasi yang sesuai telah ditinjau.'}
    @app.get('/api/exam-readiness/ielts-reference')
    def reference(request:Request,skill:str,raw:int):
        auth(request)
        try:return {'reference':raw_reference(skill,raw),'notice':'Hanya untuk 40 soal resmi IELTS Academic. Batas konversi bervariasi menurut form. Bukan prediksi EnglishPro.'}
        except ValueError as e:raise HTTPException(400,str(e))
    @app.post('/api/exam-readiness/benchmark',status_code=201)
    def add(data:Benchmark,request:Request):
        u=auth(request,csrf=True)
        if data.exam not in TARGETS or data.source not in ('official_exam','official_practice','teacher_rated') or not isinstance(data.scores,dict) or not data.scores or set(data.scores)-set(SKILLS) or not all(band_ok(data.exam,v) for v in data.scores.values()):raise HTTPException(400,'Invalid exam, source or half-band scores.')
        try:
            day=datetime.date.fromisoformat(data.date)
            if day>datetime.date.today() or (data.exam=='toefl' and day<datetime.date(2026,1,21)):raise ValueError
        except ValueError:raise HTTPException(400,'Use a valid past date; TOEFL must use the 2026 scale.')
        with connect(app_db) as db:
            if data.attempt_id:
                row=db.execute("SELECT exam,profile,finished_at FROM mock_attempts WHERE id=? AND user_id=? AND mode=? AND state='finished'",(data.attempt_id,u['id'],mode)).fetchone()
                if not row or row['exam']!=data.exam or row['profile'] not in ('academic','academic-reading-b','ibt-2026') or day<datetime.datetime.fromtimestamp(row['finished_at'],datetime.timezone.utc).date():raise HTTPException(400,'Benchmark must match a completed own mock and occur on/after it.')
            if db.execute('SELECT count(*) FROM exam_benchmarks WHERE user_id=? AND mode=?',(u['id'],mode)).fetchone()[0]>=500:raise HTTPException(409,'Benchmark limit reached. Delete old entries first.')
            cur=db.execute('INSERT INTO exam_benchmarks(user_id,mode,exam,source,date,scores,attempt_id,created_at) VALUES(?,?,?,?,?,?,?,?)',(u['id'],mode,data.exam,data.source,data.date,json.dumps(data.scores),data.attempt_id,int(time.time())))
            return {'id':cur.lastrowid,'saved':True}
    @app.delete('/api/exam-readiness/benchmark/{id}')
    def remove(id:int,request:Request):
        u=auth(request,csrf=True)
        with connect(app_db) as db:
            if not db.execute('DELETE FROM exam_benchmarks WHERE id=? AND user_id=? AND mode=?',(id,u['id'],mode)).rowcount:raise HTTPException(404,'Benchmark unavailable.')
        return {'deleted':True}
