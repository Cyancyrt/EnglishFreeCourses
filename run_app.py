import argparse,getpass,os,sqlite3
from englishpro.core import ROOT,migrate,connect,create_user,audit

def main():
    p=argparse.ArgumentParser(description='EnglishPro local app');p.add_argument('--preview',action='store_true',help='Explicit draft preview');p.add_argument('--port',type=int,default=8000);p.add_argument('--create-admin',action='store_true');p.add_argument('--username',default='admin');a=p.parse_args()
    if not (ROOT/'output/content.sqlite').is_file():p.error('Run install_app.bat or python compact_restore.py first.')
    dbpath=ROOT/'runtime/app.sqlite';migrate(dbpath)
    if a.create_admin:
        password=getpass.getpass('Admin password (12+ characters): ')
        if password!=getpass.getpass('Repeat password: '):p.error('Passwords do not match')
        try:
            with connect(dbpath) as db:uid=create_user(db,a.username,'Administrator',password,'admin');audit(db,uid,'local_admin_bootstrap',uid)
        except (ValueError,sqlite3.IntegrityError) as e:p.error(str(e))
        print('Admin created.');return
    import uvicorn
    from englishpro.app import create_app
    mode='preview' if a.preview else 'approved';print(f'EnglishPro {mode}: http://127.0.0.1:{a.port}')
    uvicorn.run(create_app(app_db=dbpath,mode=mode),host='127.0.0.1',port=a.port,proxy_headers=False)
if __name__=='__main__':main()
