"""Read-only structural and provenance audit of the actual release database."""
import collections,hashlib,json,re,sqlite3,sys,wave
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from englishpro.core import connect
from englishpro.learning import validate,check_response,norm
from englishpro.catalog import Catalog
from englishpro.release_content import IDS
from englishpro.mock import blueprint,BANK,MODULES

def main():
    from argparse import ArgumentParser
    ap=ArgumentParser();ap.add_argument('--baseline',type=Path);a=ap.parse_args()
    errors=[];counts=collections.Counter();keys=collections.Counter();exact=collections.defaultdict(list);patterns=collections.defaultdict(list);audio=0;seconds=0;objectives=0;subjectives=0;profiles=[]
    cat=Catalog(ROOT/'output/content.sqlite','preview')
    with connect(cat.path,True) as db:
        integrity=db.execute('PRAGMA integrity_check').fetchone()[0];fk=len(db.execute('PRAGMA foreign_key_check').fetchall());drafts={r['id']:dict(r) for r in db.execute('SELECT * FROM draft_items')}
        for id,r in drafts.items():
            kind=r['kind'];p=json.loads(r['payload_json']);counts[kind]+=1
            try:
                if kind in ('exercise','lesson') and id.startswith(('p3-','p4-','p5-','p6-','p7-')):validate(kind,r['skill'],r['exam_scope'],p,db)
                if kind in ('question','exercise'):
                    stem=p['stem'];typ=p.get('exercise_type','legacy');options=p.get('options',p.get('tokens',p.get('left',[])));sid=p.get('stimulus_id')
                    if not stem.strip():raise ValueError('Empty stem')
                    if sid and (sid not in drafts or drafts[sid]['kind'] not in ('transcript','passage')):raise ValueError('Missing stimulus')
                    if kind=='question':
                        if len(options)!=4 or len(set(map(norm,options)))!=4 or type(p['answer_index'])!=int or not 0<=p['answer_index']<4 or not p['explanation'].strip():raise ValueError('Legacy key invalid')
                        objectives+=1;keys['legacy:'+str(p['answer_index'])]+=1
                    elif 'key' in p:
                        objectives+=1;k=p['key'];v=k[0] if typ in ('cloze','short_answer') else k
                        if not check_response(p,v,True)['correct']:raise ValueError('Expected key does not score correct')
                        if typ=='mcq':keys['mcq:'+str(k)]+=1
                    else:subjectives+=1
                    exact[(r['exam_scope'],r['skill'],typ,norm(stem),sid,json.dumps(options,ensure_ascii=False),json.dumps(p.get('key',p.get('answer_index'))))].append(id)
                    patterns[(r['exam_scope'],r['skill'],re.sub(r'\d+','<N>',norm(stem)))].append(id)
                    public=cat.get(id)
                    if not public or any(k in public['payload'] for k in ('answer_index','key','explanation')):raise ValueError('Missing item or private key in learner payload')
                elif kind=='transcript':
                    path=cat.media(id)
                    if not path:raise ValueError('Invalid audio path/hash')
                    with wave.open(str(path)) as w:
                        if not w.getnframes():raise ValueError('Empty WAV')
                        seconds+=w.getnframes()/w.getframerate();audio+=1
                    if 'text' in cat.get(id)['payload']:raise ValueError('Transcript exposed')
                elif kind=='passage' and not p.get('text','').strip():raise ValueError('Empty passage')
                elif kind=='prompt' and not(p.get('prompt') and p.get('rubric')):raise ValueError('Missing prompt/rubric')
                elif kind=='lesson' and not(p.get('title') and p.get('body')):raise ValueError('Missing lesson')
            except (ValueError,KeyError,TypeError,OSError,wave.Error) as e:errors.append({'id':id,'error':str(e)})
        for exam,mod in MODULES.items():
            for profile in mod.PROFILES:
                secs=blueprint(exam,profile);ids=[];missing=[]
                for sec in secs:
                    for g,n in sec['quota'].items():
                        selected=[id for id in BANK[exam][g] if id in drafts][:n];ids+=selected
                        if len(selected)<n:missing.append({'task':g,'missing':n-len(selected)})
                profiles.append({'exam':exam,'profile':profile,'count':len(ids),'unique':len(set(ids)),'missing':missing,'seconds':sum(s['seconds'] for s in secs)})
        summary={'version':'1.0.0','release_class':'local development preview','integrity':integrity,'foreign_key_violations':fk,'draft_counts':dict(counts),'total_objects':sum(counts.values()),'objective_questions':objectives,'typed_subjective':subjectives,'structural_errors':errors,'audio_verified':audio,'audio_seconds':round(seconds,2),'exact_signature_groups': [v for v in exact.values() if len(v)>1],'repeated_instruction_groups':[{'scope':k[0],'skill':k[1],'instruction':k[2],'ids':v} for k,v in patterns.items() if len(v)>1],'answer_positions':dict(keys),'mock_profiles':profiles,'raw_by_source':dict(db.execute('SELECT source_id,count(*) FROM content GROUP BY source_id')),'catalog_rows':db.execute('SELECT count(*) FROM learning_catalog').fetchone()[0],'vocabulary_candidates':db.execute('SELECT count(*) FROM starter_words').fetchone()[0],'approved_drafts':db.execute('SELECT count(*) FROM reviewed_drafts').fetchone()[0],'review_events':db.execute('SELECT count(*) FROM review_events').fetchone()[0],'reviewed_raw':db.execute('SELECT count(*) FROM reviewed_content').fetchone()[0],'semantic_review':'Not independent; four known ambiguous distractors corrected; repeated instructions are flags, not proof of duplicate questions. No certification.'}
        if a.baseline:
            base=a.baseline.resolve();db.execute('ATTACH DATABASE ? AS old',(str(base/'output/content.sqlite'),));comparison={}
            for table in ('content','learning_catalog','starter_words','draft_items','author_revisions','review_events','acquisition_history'):
                comparison[table]={'baseline':db.execute(f'SELECT count(*) FROM old.{table}').fetchone()[0],'current':db.execute(f'SELECT count(*) FROM main.{table}').fetchone()[0],'old_missing_or_changed':db.execute(f'SELECT count(*) FROM (SELECT * FROM old.{table} EXCEPT SELECT * FROM main.{table})').fetchone()[0]}
            changed=[r[0] for r in db.execute('SELECT id FROM old.draft_items EXCEPT SELECT id FROM main.draft_items')];summary['missing_old_ids']=changed;summary['changed_draft_ids']=[r[0] for r in db.execute('SELECT o.id FROM old.draft_items o JOIN main.draft_items n ON n.id=o.id WHERE o.payload_json!=n.payload_json OR o.origin!=n.origin ORDER BY o.id')];summary['baseline_comparison']=comparison
            files=[p for p in (base/'data').rglob('*') if p.is_file()];bad=[]
            for p in files:
                target=ROOT/p.relative_to(base)
                if not target.is_file() or hashlib.sha256(p.read_bytes()).digest()!=hashlib.sha256(target.read_bytes()).digest():bad.append(str(p.relative_to(base)))
            summary['baseline_data_files_checked']=len(files);summary['baseline_data_file_changes']=bad
    (ROOT/'output/phase8_final_audit.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding='utf8')
    print(json.dumps({k:v for k,v in summary.items() if k not in ('repeated_instruction_groups','mock_profiles')},indent=2))
    if integrity!='ok' or fk or errors or any(p['missing'] or p['count']!=p['unique'] for p in profiles) or (a.baseline and (summary['missing_old_ids'] or summary['baseline_data_file_changes'] or set(summary['changed_draft_ids'])!=set(IDS))):return 1
    return 0
if __name__=='__main__':raise SystemExit(main())
