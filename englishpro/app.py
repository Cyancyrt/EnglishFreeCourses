"""EnglishPro Phase 2: local-first authenticated modular web application."""
import hashlib,hmac,json,os,sqlite3,time
from pathlib import Path
from typing import Literal
from fastapi import FastAPI, HTTPException, Request, Response, Query
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, ConfigDict
from starlette.middleware.trustedhost import TrustedHostMiddleware
from .core import ROOT,ROLES,connect,migrate,create_user,validate_account,password_hash,verify,issue_session,get_session,digest,audit,rate_limit
from .catalog import Catalog,TRACKS,KINDS,fingerprint,safe_item
import governance
from .security import BoundedBodyMiddleware
from .lesson_plus import guide
from .glossary import for_lesson
from .dictionary import search as dictionary_search

class Model(BaseModel): model_config=ConfigDict(extra='forbid')
class Register(Model):
    username:str=Field(min_length=3,max_length=40);display_name:str=Field(min_length=1,max_length=80);password:str=Field(min_length=12,max_length=128)
class Login(Model):
    username:str=Field(min_length=1,max_length=40);password:str=Field(min_length=1,max_length=128)
class Profile(Model):
    display_name:str=Field(min_length=1,max_length=80);track:Literal['TOEFL','IELTS','TOEIC']
class Password(Model):
    current:str=Field(min_length=1,max_length=128);new:str=Field(min_length=12,max_length=128)
class Progress(Model):
    completed:bool|None=None;saved:bool|None=None
class Answer(Model):
    choice:int=Field(ge=0,le=20);revision:str=Field(min_length=64,max_length=64)
class AccountCreate(Register):
    role:Literal['learner','admin','rights_reviewer','pedagogy_reviewer']
class AccountUpdate(Model):
    role:Literal['learner','admin','rights_reviewer','pedagogy_reviewer'];active:bool
class Review(Model):
    target_type:Literal['raw','draft'];target_id:str=Field(min_length=1,max_length=160);dimension:Literal['rights','pedagogy'];decision:Literal['approved','rejected'];revision:str=Field(min_length=64,max_length=64);evidence:str=Field(min_length=12,max_length=4000)

def create_app(content_db=ROOT/'output/content.sqlite',app_db=ROOT/'runtime/app.sqlite',mode='approved',secure_cookie=False,allowed_hosts=None):
    if mode not in ('preview','approved'):raise ValueError('Invalid content mode')
    content_db=Path(content_db);app_db=Path(app_db);migrate(app_db)
    with connect(content_db) as db: governance.setup(db)
    catalog=Catalog(content_db,mode)
    app=FastAPI(title='EnglishPro',version='2.4.0',docs_url=None,redoc_url=None,openapi_url=None)
    app.add_middleware(TrustedHostMiddleware,allowed_hosts=allowed_hosts or ['localhost','127.0.0.1','testserver'])
    web=ROOT/'englishpro/web';app.mount('/assets',StaticFiles(directory=web/'assets'),name='assets')
    app.add_middleware(BoundedBodyMiddleware)
    # Same-origin session cookies and request-size bound before JSON parsing.
    @app.middleware('http')
    async def security(request,call_next):
        if request.method not in ('GET','HEAD','OPTIONS'):
            origin=request.headers.get('origin');expected=f'{request.url.scheme}://{request.headers.get("host", "")}'
            if request.headers.get('x-englishpro')!='1' or (origin and origin!=expected):return JSONResponse({'detail':'Cross-origin request denied'},403)
            try:
                length=int(request.headers.get('content-length','0'))
                if length<0:return JSONResponse({'detail':'Invalid content length'},400)
                if length>32768:return JSONResponse({'detail':'Request too large'},413)
            except ValueError:return JSONResponse({'detail':'Invalid content length'},400)
            if request.headers.get('transfer-encoding') or (request.headers.get('content-type','').startswith('application/json') and request.headers.get('content-length') is None):return JSONResponse({'detail':'Chunked request bodies are not supported'},413)
        response=await call_next(request)
        response.headers['Permissions-Policy']='microphone=(self), camera=(), geolocation=()';response.headers['X-Content-Type-Options']='nosniff';response.headers['X-Frame-Options']='DENY';response.headers['Referrer-Policy']='no-referrer'
        response.headers['Content-Security-Policy']="default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; media-src 'self' blob:; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'; object-src 'none'"
        if not request.url.path.startswith('/assets/'):response.headers['Cache-Control']='no-store'
        return response
    def fail(code,message):raise HTTPException(code,message)
    def auth(request,roles=None,csrf=False):
        with connect(app_db) as db:u=get_session(db,request.cookies.get('ep_session'))
        if not u:fail(401,'Please sign in.')
        if roles and u['role'] not in roles:fail(403,'Access denied.')
        if csrf and not hmac.compare_digest(u['csrf'].encode(),request.headers.get('x-csrf-token','').encode()):fail(403,'Invalid session token.')
        return u
    def me(u):return {k:u[k] for k in ('id','username','display_name','role','track','csrf')}
    def cookie(response,token):response.set_cookie('ep_session',token,httponly=True,samesite='strict',secure=secure_cookie,max_age=43200,path='/')
    def throttle(request,action):
        key=action+':'+(request.client.host if request.client else 'unknown')
        with connect(app_db) as db:ok=rate_limit(db,key,limit=15 if action=='login' else 8)
        if not ok:fail(429,'Too many attempts. Try again later.')
    @app.get('/')
    def home():return FileResponse(web/'index.html')
    @app.get('/api/config')
    def config():return {'version':'2.4.0','mode':mode,'registration_open':mode=='preview' or catalog.counts()['total']>0,'official_exam':False}
    @app.get('/api/health')
    def health():
        with connect(content_db,True) as c,connect(app_db) as a:c.execute('SELECT 1 FROM draft_items LIMIT 1').fetchone();a.execute('SELECT 1 FROM users LIMIT 1').fetchone()
        return {'status':'ok','mode':mode}
    @app.post('/api/register',status_code=201)
    def register(data:Register,request:Request,response:Response):
        throttle(request,'register')
        if mode=='approved' and not catalog.counts()['total']:fail(403,'Enrollment is paused until content is approved.')
        try:
            with connect(app_db) as db:
                uid=create_user(db,data.username,data.display_name,data.password);token,_=issue_session(db,uid);u=get_session(db,token);audit(db,uid,'register',uid)
        except ValueError as e:fail(400,str(e))
        except sqlite3.IntegrityError:fail(409,'Username unavailable.')
        cookie(response,token);return me(u)
    @app.post('/api/login')
    def login(data:Login,request:Request,response:Response):
        throttle(request,'login')
        with connect(app_db) as db:
            u=db.execute('SELECT * FROM users WHERE username=?',(data.username.strip().lower(),)).fetchone()
            # Dummy hash uses same KDF cost for missing user.
            valid=verify(data.password,u['password_hash'] if u else 'scrypt$'+'00'*16+'$'+'00'*32)
            if not u or not valid or not u['active']:fail(401,'Invalid credentials.')
            old=request.cookies.get('ep_session')
            if old:db.execute('DELETE FROM sessions WHERE token_hash=?',(digest(old),))
            token,_=issue_session(db,u['id']);audit(db,u['id'],'login',u['id']);u=get_session(db,token)
        cookie(response,token);return me(u)
    @app.get('/api/me')
    def identity(request:Request):return me(auth(request))
    @app.post('/api/logout')
    def logout(request:Request,response:Response):
        u=auth(request,csrf=True)
        with connect(app_db) as db:db.execute('DELETE FROM sessions WHERE token_hash=?',(digest(request.cookies['ep_session']),));audit(db,u['id'],'logout',u['id'])
        response.delete_cookie('ep_session',path='/',secure=secure_cookie,httponly=True,samesite='strict');return {'ok':True}
    @app.patch('/api/me')
    def profile(data:Profile,request:Request):
        u=auth(request,csrf=True);name=data.display_name.strip()
        if not name or not name.isprintable():fail(400,'Invalid display name.')
        with connect(app_db) as db:db.execute('UPDATE users SET display_name=?,track=? WHERE id=?',(name,data.track,u['id']));audit(db,u['id'],'profile',u['id'])
        return {'ok':True}
    @app.post('/api/me/password')
    def change_password(data:Password,request:Request,response:Response):
        u=auth(request,csrf=True);throttle(request,'password')
        if not verify(data.current,u['password_hash']):fail(400,'Current password is incorrect.')
        with connect(app_db) as db:
            db.execute('UPDATE users SET password_hash=? WHERE id=?',(password_hash(data.new),u['id']));db.execute('DELETE FROM sessions WHERE user_id=?',(u['id'],));token,_=issue_session(db,u['id']);audit(db,u['id'],'password_change',u['id']);new=get_session(db,token)
        cookie(response,token);return me(new)
    @app.get('/api/tracks')
    def tracks(request:Request):auth(request);return TRACKS
    @app.get('/api/catalog')
    def items(request:Request,q:str=Query('',max_length=120),track:Literal['','TOEFL','IELTS','TOEIC']='',skill:str=Query('',max_length=40),kind:str=Query('',max_length=30),offset:int=Query(0,ge=0,le=1000000),limit:int=Query(24,ge=1,le=100)):
        auth(request);return catalog.list(q,track,skill,kind,offset,limit)
    @app.get('/api/catalog/{item_id}')
    def item(item_id:str,request:Request):
        u=auth(request);r=catalog.get(item_id)
        if not r:fail(404,'Content unavailable.')
        with connect(app_db) as db:p=db.execute('SELECT completed,saved FROM progress WHERE user_id=? AND item_id=? AND mode=? AND fingerprint=?',(u['id'],item_id,mode,r['revision'])).fetchone()
        r['progress']=dict(p) if p else {'completed':False,'saved':False}
        extra=guide(r,mode)
        if extra:r['lesson_guide']=extra
        if r['kind']=='lesson':r['glossary']=for_lesson({**r['payload'],**(extra or {}),'skill':r['skill'].title()})
        return r
    @app.get('/api/vocabulary')
    def vocabulary(request:Request,q:str=Query('',max_length=120),offset:int=Query(0,ge=0,le=1000000),limit:int=Query(24,ge=1,le=100)):
        auth(request);return catalog.vocabulary(q,offset,limit)
    @app.get('/api/dictionary')
    def dictionary(request:Request,q:str=Query('',max_length=120),offset:int=Query(0,ge=0,le=1000000),limit:int=Query(24,ge=1,le=48),defined:bool=False):
        auth(request);return dictionary_search(content_db,mode,q,offset,limit,defined)
    @app.get('/api/pronunciation')
    def word_audio(request:Request,word:str=Query(...,min_length=1,max_length=120)):
        auth(request)
        from .pronunciation import audio_path
        path=audio_path(word) if mode=='preview' else None
        if not path:fail(404,'Pronunciation audio unavailable.')
        return FileResponse(path,media_type='audio/wav',headers={'Cache-Control':'private, max-age=3600'})
    @app.get('/api/media/{item_id}')
    def audio(item_id:str,request:Request):
        auth(request);path=catalog.media(item_id)
        if not path:fail(404,'Media unavailable.')
        return FileResponse(path,media_type='audio/wav',headers={'Cache-Control':'no-store'})
    @app.put('/api/progress/{item_id}')
    def progress(item_id:str,data:Progress,request:Request):
        u=auth(request,csrf=True);r=catalog.get(item_id)
        if not r:fail(404,'Content unavailable.')
        if data.completed is not None and r['kind'] in ('question','exercise'):fail(400,'Submit a practice answer instead.')
        with connect(app_db) as db:
            p=db.execute('SELECT completed,saved FROM progress WHERE user_id=? AND item_id=? AND mode=? AND fingerprint=?',(u['id'],item_id,mode,r['revision'])).fetchone();completed=data.completed if data.completed is not None else (p['completed'] if p else 0);saved=data.saved if data.saved is not None else (p['saved'] if p else 0)
            db.execute('INSERT INTO progress VALUES(?,?,?,?,?,?,?) ON CONFLICT(user_id,item_id,mode) DO UPDATE SET fingerprint=excluded.fingerprint,completed=excluded.completed,saved=excluded.saved,updated_at=excluded.updated_at',(u['id'],item_id,mode,r['revision'],int(completed),int(saved),int(time.time())))
        return {'completed':bool(completed),'saved':bool(saved)}
    @app.post('/api/practice/{item_id}/answer')
    def answer(item_id:str,data:Answer,request:Request):
        u=auth(request,csrf=True)
        with connect(content_db,True) as db:
            r=catalog.get_row(db,item_id)
            if not r or r['kind']!='question':fail(404,'Question unavailable.')
            if fingerprint(r)!=data.revision:fail(409,'Content changed. Reload the question.')
            p=json.loads(r['payload_json']);options=p.get('options',[]);key=p.get('answer_index')
            if not isinstance(key,int) or not 0<=key<len(options):fail(409,'Question is not gradable.')
            if data.choice>=len(options):fail(400,'Invalid choice.')
            correct=data.choice==key
        with connect(app_db) as db:
            db.execute('INSERT INTO attempts(user_id,item_id,mode,fingerprint,choice,correct,created_at) VALUES(?,?,?,?,?,?,?)',(u['id'],item_id,mode,data.revision,data.choice,int(correct),int(time.time())))
            db.execute('INSERT INTO progress VALUES(?,?,?,?,1,0,?) ON CONFLICT(user_id,item_id,mode) DO UPDATE SET saved=CASE WHEN progress.fingerprint=excluded.fingerprint THEN progress.saved ELSE 0 END,fingerprint=excluded.fingerprint,completed=1,updated_at=excluded.updated_at',(u['id'],item_id,mode,data.revision,int(time.time())))
        return {'correct':correct,'answer_index':key,'explanation':p.get('explanation',''),'official_score':False}
    @app.get('/api/dashboard')
    def dashboard(request:Request):
        u=auth(request);counts=catalog.counts()
        with connect(app_db) as db:
            progress_rows=db.execute('SELECT * FROM progress WHERE user_id=? AND mode=? ORDER BY updated_at DESC',(u['id'],mode)).fetchall()
            attempts=db.execute('SELECT count(*) total,coalesce(sum(correct),0) correct FROM attempts WHERE user_id=? AND mode=?',(u['id'],mode)).fetchone()
            sessions=db.execute('SELECT item_id,revision,submitted,result FROM learning_sessions WHERE user_id=? AND mode=?',(u['id'],mode)).fetchall()
        saved=[];completed=0;recent=[]
        for p in progress_rows:
            item=catalog.get(p['item_id'])
            if not item or item['revision']!=p['fingerprint']:continue
            if p['completed']:completed+=1
            if p['saved']:saved.append(item)
            if len(recent)<6:recent.append(item)
        learning={'submitted':0,'in_progress':0,'objective':0,'correct':0}
        for r in sessions:
            item=catalog.get(r['item_id'])
            if not item or item['revision']!=r['revision']:continue
            if not r['submitted']:learning['in_progress']+=1;continue
            learning['submitted']+=1;result=json.loads(r['result'])
            if result['correct'] is not None:learning['objective']+=1;learning['correct']+=int(result['correct'])
        return {'learning':learning,'catalog':counts,'completed':completed,'saved':saved,'recent':recent,'attempts':dict(attempts),'track':u['track']}
    @app.get('/api/admin/users')
    def users(request:Request):
        auth(request,('admin',))
        with connect(app_db) as db:return {'items':[dict(r) for r in db.execute('SELECT id,username,display_name,role,active,track,created_at FROM users ORDER BY id LIMIT 500')]}
    @app.post('/api/admin/users',status_code=201)
    def admin_create(data:AccountCreate,request:Request):
        u=auth(request,('admin',),True)
        if data.role=='learner' and mode=='approved' and not catalog.counts()['total']:fail(403,'Enrollment paused until content is approved.')
        try:
            with connect(app_db) as db:uid=create_user(db,data.username,data.display_name,data.password,data.role);audit(db,u['id'],'account_create',f'{uid}:{data.role}')
        except ValueError as e:fail(400,str(e))
        except sqlite3.IntegrityError:fail(409,'Username unavailable.')
        return {'id':uid}
    @app.patch('/api/admin/users/{uid}')
    def update_user(uid:int,data:AccountUpdate,request:Request):
        u=auth(request,('admin',),True)
        if uid==u['id']:fail(400,'Cannot change your own role or status.')
        with connect(app_db) as db:
            if not db.execute('SELECT 1 FROM users WHERE id=?',(uid,)).fetchone():fail(404,'User not found.')
            db.execute('UPDATE users SET role=?,active=? WHERE id=?',(data.role,int(data.active),uid));db.execute('DELETE FROM sessions WHERE user_id=?',(uid,));audit(db,u['id'],'account_update',f'{uid}:{data.role}:{data.active}')
        return {'ok':True}
    @app.get('/api/admin/sources')
    def sources(request:Request):
        auth(request,('admin','rights_reviewer','pedagogy_reviewer'))
        with connect(content_db,True) as db:
            counts=[dict(r) for r in db.execute('SELECT source_id,license,count(*) AS total FROM content GROUP BY source_id,license')];reviews=db.execute('SELECT count(*) FROM review_events').fetchone()[0]
        return {'registry':json.loads((ROOT/'sources.json').read_text(encoding='utf8')),'counts':counts,'review_events':reviews}
    @app.get('/api/admin/review')
    def review_queue(request:Request,target_type:Literal['raw','draft']='draft',q:str=Query('',max_length=120),offset:int=Query(0,ge=0),limit:int=Query(20,ge=1,le=100)):
        auth(request,('admin','rights_reviewer','pedagogy_reviewer'))
        table='content' if target_type=='raw' else 'draft_items'
        with connect(content_db,True) as db:
            rows=db.execute(f'SELECT * FROM {table} WHERE instr(lower(id),lower(?))>0 ORDER BY id LIMIT ? OFFSET ?',(q,limit,offset)).fetchall();out=[]
            for r in rows:
                fp=db.execute('SELECT fingerprint FROM review_targets WHERE target_type=? AND target_id=?',(target_type,r['id'])).fetchone()[0]
                decisions=[dict(e) for e in db.execute('SELECT dimension,decision,reviewer,evidence,created_at FROM effective_review WHERE target_type=? AND target_id=? AND fingerprint=?',(target_type,r['id'],fp))]
                out.append({'id':r['id'],'kind':r['kind'],'revision':hashlib.sha256(fp.encode()).hexdigest(),'payload':json.loads(r['payload_json']),'license':r['license'] if target_type=='raw' else 'original draft — verify rights','source_url':r['source_url'] if target_type=='raw' else None,'decisions':decisions})
            total=db.execute(f'SELECT count(*) FROM {table} WHERE instr(lower(id),lower(?))>0',(q,)).fetchone()[0]
        return {'items':out,'total':total,'offset':offset,'limit':limit}
    @app.post('/api/admin/review')
    def review(data:Review,request:Request):
        u=auth(request,('rights_reviewer','pedagogy_reviewer'),True)
        if u['role']!=data.dimension+'_reviewer':fail(403,'Wrong review role.')
        if len(data.evidence.strip())<12:fail(400,'Review evidence required.')
        try:
            with connect(content_db) as db:
                db.execute('BEGIN IMMEDIATE')
                r=db.execute('SELECT fingerprint FROM review_targets WHERE target_type=? AND target_id=?',(data.target_type,data.target_id)).fetchone()
                if not r:fail(404,'Unknown content.')
                if hashlib.sha256(r[0].encode()).hexdigest()!=data.revision:fail(409,'Content changed; reload before reviewing.')
                other=db.execute("SELECT 1 FROM effective_review WHERE target_type=? AND target_id=? AND fingerprint=? AND dimension!=? AND reviewer=? AND decision='approved'",(data.target_type,data.target_id,r[0],data.dimension,'app:'+str(u['id'])+':'+u['username'])).fetchone()
                if other and data.decision=='approved':fail(403,'Independent reviewer required.')
                governance.decide(db,data.target_type,data.target_id,data.dimension,data.decision,'app:'+str(u['id'])+':'+u['username'],data.evidence)
        except ValueError as e:fail(400,str(e))
        with connect(app_db) as db:audit(db,u['id'],'content_review',f'{data.target_type}:{data.target_id}:{data.dimension}:{data.decision}')
        return {'ok':True,'note':'Live catalog uses latest review; re-export snapshots separately.'}
    @app.get('/api/admin/audit')
    def audit_log(request:Request):
        auth(request,('admin',))
        with connect(app_db) as db:return {'items':[dict(r) for r in db.execute('SELECT * FROM audit ORDER BY id DESC LIMIT 100')]}
    from .learning import mount
    mount(app,auth,catalog,content_db,app_db,mode)
    from .toefl import mount as mount_toefl
    mount_toefl(app,auth,catalog,content_db,app_db,mode)
    from .ielts import mount as mount_ielts
    mount_ielts(app,auth,catalog,content_db,app_db,mode)
    from .toeic import mount as mount_toeic
    mount_toeic(app,auth,catalog,content_db,app_db,mode)
    from .mock import mount as mount_mock
    from .intelligence import mount as mount_intelligence
    mount_mock(app,auth,catalog,content_db,app_db,mode)
    mount_intelligence(app,auth,catalog,content_db,app_db,mode)
    from .placement import mount as mount_placement
    mount_placement(app,auth,catalog,content_db,app_db,mode)
    from .course import mount as mount_course
    mount_course(app,auth,app_db,mode)
    from .exam_readiness import mount as mount_exam_readiness
    mount_exam_readiness(app,auth,app_db,mode)
    from .reference import mount as mount_reference
    mount_reference(app,auth,mode)
    return app
