"""IELTS 2026 reference profiles; original formative drills, not official forms."""
import json
from .core import ROOT
from .toefl import section,mount as mount_timed
READING=[('mcq','Multiple choice','mcq'),('multiple','Multiple answers','multi_select'),('information','True / False / Not Given','mcq'),('views','Yes / No / Not Given','mcq'),('locate','Matching information','mcq'),('headings','Matching headings','matching'),('features','Matching features','matching'),('endings','Matching sentence endings','matching'),('sentence','Sentence completion','cloze'),('summary','Summary / notes / table / flow completion','cloze'),('diagram','Diagram label completion','cloze'),('short','Short answer','short_answer')]
TASKS={f'{p}_{k}':(label,'reading',typ) for p in ('ac','gt') for k,label,typ in READING}
TASKS.update({k:(label,'listening',typ) for k,label,typ in [('li_choice','Multiple choice','mcq'),('li_multiple','Multiple answers','multi_select'),('li_match','Matching','matching'),('li_map','Plan / map / diagram labels','cloze'),('li_form','Form / notes / table / flow / summary completion','cloze'),('li_sentence','Sentence completion','cloze'),('li_short','Short answer','short_answer')]})
TASKS.update({k:(label,'writing','essay') for k,label in [('ac_w1','Academic Task 1: visual description'),('gt_w1','General Training Task 1: letter'),('ac_w2','Academic Task 2: essay'),('gt_w2','General Training Task 2: essay')]})
TASKS.update({f'sp{i}':(f'Speaking Part {i}: {label}','speaking','speaking') for i,label in enumerate(['interview','long turn','discussion'],1)})
BANK=json.loads((ROOT/'data/ielts_tasks.json').read_text(encoding='utf8'))
assert set(BANK)==set(TASKS) and len({i for ids in BANK.values() for i in ids})==sum(map(len,BANK.values()))
def profile(p,name):
    return dict(name=name,version='ielts-2026-reference',official_score='0–9 bands; no conversion in practice',official_adaptive=False,sections={
      'listening':section('Listening',40,30,[k for k in TASKS if k.startswith('li_')],600,'0–9'),
      'reading':section('Reading',40,60,[p+'_'+k for k,_,_ in READING],1200,'0–9'),
      'writing':section('Writing',2,60,[p+'_w1',p+'_w2'],3600,'0–9'),
      'speaking':section('Speaking',3,'11–14',['sp1','sp2','sp3'],840,'0–9')})
PROFILES={'academic':profile('ac','IELTS Academic'),'general':profile('gt','IELTS General Training')}
SOURCES=['https://ielts.org/take-a-test/test-types/ielts-academic-test','https://ielts.org/take-a-test/test-types/ielts-general-training-test','https://ielts.org/take-a-test/your-results/ielts-scoring-in-detail']
def mount(app,auth,catalog,content_db,app_db,mode):
    mount_timed(app,auth,catalog,content_db,app_db,mode,config=('ielts','IELTS','p5-',PROFILES,TASKS,BANK,SOURCES,'Original pilot drills, not official IELTS. Reading and writing differ by profile; listening and speaking are shared. Objective items use all-or-nothing raw accuracy, not bands. Listening can be replayed; writing and speaking use self-review.',()))
