"""Audit all objective baseline explanations and lesson links using the actual JS recommender.
Optional developer QA; Node.js is not required at application runtime.
Run after compact restore.
"""
from pathlib import Path
import json,sqlite3,subprocess
ROOT=Path(__file__).resolve().parents[1]
with sqlite3.connect(ROOT/'output/content.sqlite') as c:
    items=[dict(id=i,kind=k,skill=s,exam_scope=e,payload=json.loads(p)) for i,k,s,e,p in c.execute("SELECT id,kind,skill,exam_scope,payload_json FROM draft_items")]
lessons={i['id']:i['payload']['title'] for i in items if i['kind']=='lesson'}
objective=[i for i in items if i['kind'] in ('exercise','question') and 'explanation' in i['payload']]
js=(ROOT/'englishpro/web/assets/app.js').read_text(); part=js[js.index('function reviewLessonCandidates'):js.index('async function loadReviewLinks')]; ans=js[js.index('function answerText'):js.index('function reviewReturnAvailable')]
runner=part+'\n'+ans+'''
const assert=require('node:assert/strict');
assert.equal(answerText({exercise_type:'mcq',options:['one','two']},1),'two');
assert.equal(answerText({exercise_type:'multi_select',options:['a','b','c']},[0,2]),'a; c');
assert.equal(answerText({exercise_type:'reorder',tokens:['two','one']},[1,0]),'one two');
assert.equal(answerText({exercise_type:'matching',left:['A','B'],right:['1','2']},[1,0]),'A → 2; B → 1');
assert.equal(answerText({exercise_type:'cloze'},['one','two']),'one / two');
assert.equal(answerText({exercise_type:'short_answer'},null),'Tidak dijawab');
const input=JSON.parse(require('fs').readFileSync(0,'utf8'));
console.log(JSON.stringify(input.map(i=>({id:i.id,links:reviewLessonCandidates(i,i.payload.explanation)}))));
'''
result=json.loads(subprocess.run(['node','-e',runner],input=json.dumps(objective),text=True,capture_output=True,check=True).stdout)
assert len(objective)==999 and len(lessons)==63
assert all(i['payload']['explanation'].strip() for i in objective)
assert all(x['links'] and all(y['id'] in lessons for y in x['links']) for x in result)
lookup={x['id']:x['links'] for x in result}
assert lookup['question-001'][0]['id']=='lesson-001'
assert lookup['question-002'][0]['id']=='lesson-002'
assert lookup['question-003'][0]['id']=='lesson-003'
assert lookup['question-294'][0]['id']=='lesson-011'
report={'objective_items':len(objective),'with_nonempty_original_explanation':len(objective),'lessons':len(lessons),'with_valid_recommendation':len(result),'concept_or_unit_match_first':sum(x['links'][0]['exact'] for x in result),'supporting_skill_or_exam_fallback_first':sum(not x['links'][0]['exact'] for x in result),'answer_text_cases':6,'method':'Structural link audit, not independent pedagogical or distractor-level validation. Only visible catalog lessons are rendered in UI.'}
path=ROOT/'output/browser/review_link_audit.json';path.write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
