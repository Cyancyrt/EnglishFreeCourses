"""Local application storage, migrations and authentication primitives."""
import contextlib, hashlib, hmac, re, secrets, sqlite3, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
ROLES = ('learner','admin','rights_reviewer','pedagogy_reviewer')
USERNAME = re.compile(r'[a-z0-9][a-z0-9_.-]{2,39}\Z')
@contextlib.contextmanager
def connect(path, readonly=False):
    db=sqlite3.connect(Path(path).resolve().as_uri()+'?mode=ro' if readonly else str(path),uri=readonly,timeout=10)
    db.row_factory=sqlite3.Row
    db.execute('PRAGMA foreign_keys=ON')
    try:
        with db: yield db
    finally: db.close()

def migrate(path):
    Path(path).parent.mkdir(parents=True,exist_ok=True)
    with connect(path) as db:
        version=db.execute('PRAGMA user_version').fetchone()[0]
        if version>8: raise RuntimeError('Unsupported app database version')
        if version==0:
            db.executescript('''BEGIN;
            CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, username TEXT UNIQUE NOT NULL, display_name TEXT NOT NULL, password_hash TEXT NOT NULL, role TEXT NOT NULL CHECK(role IN ('learner','admin','rights_reviewer','pedagogy_reviewer')), active INTEGER NOT NULL DEFAULT 1, track TEXT NOT NULL DEFAULT 'TOEFL', created_at INTEGER NOT NULL);
            CREATE TABLE IF NOT EXISTS sessions(token_hash TEXT PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE, csrf TEXT NOT NULL, expires INTEGER NOT NULL);
            CREATE INDEX IF NOT EXISTS sessions_user ON sessions(user_id);
            CREATE TABLE IF NOT EXISTS progress(user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE, item_id TEXT NOT NULL, mode TEXT NOT NULL, fingerprint TEXT NOT NULL, completed INTEGER NOT NULL DEFAULT 0, saved INTEGER NOT NULL DEFAULT 0, updated_at INTEGER NOT NULL, PRIMARY KEY(user_id,item_id,mode));
            CREATE TABLE IF NOT EXISTS attempts(id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE, item_id TEXT NOT NULL, mode TEXT NOT NULL, fingerprint TEXT NOT NULL, choice INTEGER NOT NULL, correct INTEGER NOT NULL, created_at INTEGER NOT NULL);
            CREATE INDEX IF NOT EXISTS attempts_user ON attempts(user_id,mode,created_at);
            CREATE TABLE IF NOT EXISTS audit(id INTEGER PRIMARY KEY, actor INTEGER REFERENCES users(id), action TEXT NOT NULL, target TEXT NOT NULL, at INTEGER NOT NULL);
            CREATE TRIGGER IF NOT EXISTS audit_no_update BEFORE UPDATE ON audit BEGIN SELECT RAISE(ABORT,'append only'); END;
            CREATE TRIGGER IF NOT EXISTS audit_no_delete BEFORE DELETE ON audit BEGIN SELECT RAISE(ABORT,'append only'); END;
            CREATE TABLE IF NOT EXISTS auth_limits(key TEXT PRIMARY KEY, count INTEGER NOT NULL, expires INTEGER NOT NULL);
            PRAGMA user_version=1; COMMIT;''')
        if version<2:
            db.executescript("""BEGIN;
            CREATE TABLE IF NOT EXISTS learning_sessions(id TEXT PRIMARY KEY,user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,mode TEXT NOT NULL,item_id TEXT NOT NULL,revision TEXT NOT NULL,response TEXT,result TEXT,submitted INTEGER NOT NULL DEFAULT 0,updated_at INTEGER NOT NULL);
            CREATE INDEX IF NOT EXISTS learning_user ON learning_sessions(user_id,mode,updated_at);
            CREATE UNIQUE INDEX IF NOT EXISTS learning_open ON learning_sessions(user_id,mode,item_id,revision) WHERE submitted=0;
            PRAGMA user_version=2; COMMIT;""")
        if version<3:
            db.executescript("""BEGIN;
            CREATE TABLE IF NOT EXISTS toefl_attempts(id TEXT PRIMARY KEY,user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,mode TEXT NOT NULL,profile TEXT NOT NULL,version TEXT NOT NULL,section TEXT NOT NULL,task TEXT,slots TEXT NOT NULL,answers TEXT NOT NULL,started_at INTEGER NOT NULL,deadline INTEGER NOT NULL,state TEXT NOT NULL CHECK(state IN ('active','finished','abandoned')),finished_at INTEGER,summary TEXT,feedback TEXT);
            CREATE INDEX IF NOT EXISTS toefl_user ON toefl_attempts(user_id,mode,started_at);
            CREATE UNIQUE INDEX IF NOT EXISTS toefl_open ON toefl_attempts(user_id,mode) WHERE state='active';
            PRAGMA user_version=3; COMMIT;""")
        if version<4:
            db.executescript("""BEGIN;
            CREATE TABLE IF NOT EXISTS ielts_attempts(id TEXT PRIMARY KEY,user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,mode TEXT NOT NULL,profile TEXT NOT NULL,version TEXT NOT NULL,section TEXT NOT NULL,task TEXT,slots TEXT NOT NULL,answers TEXT NOT NULL,started_at INTEGER NOT NULL,deadline INTEGER NOT NULL,state TEXT NOT NULL CHECK(state IN ('active','finished','abandoned')),finished_at INTEGER,summary TEXT,feedback TEXT);
            CREATE INDEX IF NOT EXISTS ielts_user ON ielts_attempts(user_id,mode,started_at);
            CREATE UNIQUE INDEX IF NOT EXISTS ielts_open ON ielts_attempts(user_id,mode) WHERE state='active';
            PRAGMA user_version=4; COMMIT;""")
        if version<5:
            db.executescript("""BEGIN;
            CREATE TABLE IF NOT EXISTS toeic_attempts(id TEXT PRIMARY KEY,user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,mode TEXT NOT NULL,profile TEXT NOT NULL,version TEXT NOT NULL,section TEXT NOT NULL,task TEXT,slots TEXT NOT NULL,answers TEXT NOT NULL,started_at INTEGER NOT NULL,deadline INTEGER NOT NULL,state TEXT NOT NULL CHECK(state IN ('active','finished','abandoned')),finished_at INTEGER,summary TEXT,feedback TEXT);
            CREATE INDEX IF NOT EXISTS toeic_user ON toeic_attempts(user_id,mode,started_at);
            CREATE UNIQUE INDEX IF NOT EXISTS toeic_open ON toeic_attempts(user_id,mode) WHERE state='active';
            PRAGMA user_version=5; COMMIT;""")
        if version<6:
            db.executescript("""BEGIN;
            CREATE TABLE IF NOT EXISTS mock_attempts(id TEXT PRIMARY KEY,user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,mode TEXT NOT NULL,exam TEXT NOT NULL,profile TEXT NOT NULL,version TEXT NOT NULL,sections TEXT NOT NULL,section_index INTEGER NOT NULL,answers TEXT NOT NULL,results TEXT NOT NULL,started_at INTEGER NOT NULL,deadline INTEGER,state TEXT NOT NULL CHECK(state IN ('active','between','finished','abandoned')),finished_at INTEGER);
            CREATE INDEX IF NOT EXISTS mock_user ON mock_attempts(user_id,mode,started_at);
            CREATE UNIQUE INDEX IF NOT EXISTS mock_open ON mock_attempts(user_id,mode) WHERE state IN ('active','between');
            CREATE TABLE IF NOT EXISTS repetition_cards(user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,mode TEXT NOT NULL,item_id TEXT NOT NULL,revision TEXT NOT NULL,due_at INTEGER NOT NULL,interval_days INTEGER NOT NULL,reviews INTEGER NOT NULL,rating TEXT NOT NULL,PRIMARY KEY(user_id,mode,item_id));
            CREATE INDEX IF NOT EXISTS repetition_due ON repetition_cards(user_id,mode,due_at);
            PRAGMA user_version=6; COMMIT;""")
        if version<7:
            # Additive migration; keep all answers, scores and existing attempts.
            for table in ('toefl_attempts','ielts_attempts','toeic_attempts','mock_attempts'):
                if 'flags' not in {r['name'] for r in db.execute(f'PRAGMA table_info({table})')}:
                    db.execute(f"ALTER TABLE {table} ADD COLUMN flags TEXT NOT NULL DEFAULT '[]'")
            db.execute('PRAGMA user_version=7')
        if version<8:
            db.execute("CREATE TABLE IF NOT EXISTS placement_attempts(user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE, mode TEXT NOT NULL, state TEXT NOT NULL CHECK(state IN ('active','finished')), items TEXT NOT NULL, answers TEXT NOT NULL, started_at INTEGER NOT NULL, finished_at INTEGER, PRIMARY KEY(user_id,mode))")
            db.execute('PRAGMA user_version=8')
        db.execute('PRAGMA journal_mode=WAL')

def password_hash(password):
    salt=secrets.token_bytes(16)
    return 'scrypt$'+salt.hex()+'$'+hashlib.scrypt(password.encode(),salt=salt,n=2**14,r=8,p=1,dklen=32).hex()

def verify(password,encoded):
    try:
        algorithm,salt,expected=encoded.split('$')
        if algorithm!='scrypt': return False
        actual=hashlib.scrypt(password.encode(),salt=bytes.fromhex(salt),n=2**14,r=8,p=1,dklen=32)
        return hmac.compare_digest(actual.hex(),expected)
    except (ValueError,AttributeError): return False

def validate_account(username,display,password):
    username=username.strip().lower();display=display.strip()
    if not USERNAME.fullmatch(username): raise ValueError('Username: 3–40 lowercase letters, numbers, dots, underscores or hyphens.')
    if not 1<=len(display)<=80 or not display.isprintable(): raise ValueError('Display name must contain 1–80 printable characters.')
    if not 12<=len(password)<=128: raise ValueError('Password must contain 12–128 characters.')
    return username,display

def create_user(db,username,display,password,role='learner'):
    username,display=validate_account(username,display,password)
    if role not in ROLES: raise ValueError('Invalid role')
    return db.execute('INSERT INTO users(username,display_name,password_hash,role,created_at) VALUES(?,?,?,?,?)',(username,display,password_hash(password),role,int(time.time()))).lastrowid

def digest(value): return hashlib.sha256(value.encode()).hexdigest()
def issue_session(db,user_id):
    token=secrets.token_urlsafe(32);csrf=secrets.token_urlsafe(32);now=int(time.time())
    db.execute('DELETE FROM sessions WHERE expires<=?',(now,))
    db.execute('INSERT INTO sessions VALUES(?,?,?,?)',(digest(token),user_id,csrf,now+12*3600))
    return token,csrf

def get_session(db,token):
    if not token or len(token)>128: return None
    return db.execute('SELECT u.*,s.csrf FROM sessions s JOIN users u ON u.id=s.user_id WHERE s.token_hash=? AND s.expires>? AND u.active=1',(digest(token),int(time.time()))).fetchone()

def audit(db,actor,action,target): db.execute('INSERT INTO audit(actor,action,target,at) VALUES(?,?,?,?)',(actor,action,str(target),int(time.time())))

def rate_limit(db,key,limit=10,window=300):
    now=int(time.time());db.execute('DELETE FROM auth_limits WHERE expires<=?',(now,))
    db.execute('INSERT INTO auth_limits VALUES(?,1,?) ON CONFLICT(key) DO UPDATE SET count=count+1',(key,now+window))
    return db.execute('SELECT count FROM auth_limits WHERE key=?',(key,)).fetchone()[0]<=limit
