"""Versioned TOEIC workplace practice profiles; independent formative content."""
import json
from .core import ROOT
from .toefl import section,mount as mount_timed
TASKS={
 'p1':('Part 1 · Picture listening (illustrations)','listening','mcq'),
 'p2':('Part 2 · Question–response','listening','mcq'),
 'p3':('Part 3 · Conversations','listening','mcq'),
 'p4':('Part 4 · Talks','listening','mcq'),
 'p5':('Part 5 · Incomplete sentences','reading','mcq'),
 'p6':('Part 6 · Text completion','reading','mcq'),
 'p7_single':('Part 7 · Single passage','reading','mcq'),
 'p7_double':('Part 7 · Double passage','reading','mcq'),
 'p7_triple':('Part 7 · Triple passage','reading','mcq'),
 'sp_read':('Read a text aloud','speaking','speaking'),
 'sp_picture':('Describe a picture','speaking','speaking'),
 'sp_response':('Respond to questions','speaking','speaking'),
 'sp_info':('Respond using provided information','speaking','speaking'),
 'sp_opinion':('Express an opinion','speaking','speaking'),
 'wr_picture':('Write a sentence using a picture','writing','essay'),
 'wr_request':('Respond to a written request','writing','essay'),
 'wr_opinion':('Write an opinion essay','writing','essay'),
}
BANK=json.loads((ROOT/'data/toeic_tasks.json').read_text(encoding='utf8'))
assert set(BANK)==set(TASKS) and len({i for ids in BANK.values() for i in ids})==sum(map(len,BANK.values()))
VERSION='toeic-2026-reference'
def profile(name,score,sections):return dict(name=name,version=VERSION,official_score=score,official_adaptive=False,sections=sections)
PROFILES={
 'lr':profile('TOEIC Listening & Reading','10–990',{'listening':section('Listening',100,45,['p1','p2','p3','p4'],900,'5–495'),'reading':section('Reading',100,75,['p5','p6','p7_single','p7_double','p7_triple'],1800,'5–495')}),
 'speaking':profile('TOEIC Speaking','0–200',{'speaking':section('Speaking',11,20,['sp_read','sp_picture','sp_response','sp_info','sp_opinion'],1200,'0–200')}),
 'writing':profile('TOEIC Writing','0–200',{'writing':section('Writing',8,60,['wr_picture','wr_request','wr_opinion'],3600,'0–200')})}
SOURCES=['https://www.ets.org/toeic/about/listening-reading.html','https://www.ets.org/toeic/about/speaking-writing.html']
def mount(app,auth,catalog,content_db,app_db,mode):
    mount_timed(app,auth,catalog,content_db,app_db,mode,config=('toeic','TOEIC','p6-',PROFILES,TASKS,BANK,SOURCES,'Original short workplace drills. Picture stimuli are illustrations, not photographs; audio is synthetic and replayable. Speaking/writing use self-review; no official scaled scores.',()))
