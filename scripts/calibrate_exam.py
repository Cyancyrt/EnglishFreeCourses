"""Research-only offline score calibration from independently verified, consented paired results.
CSV columns: participant_id,split,exam,profile,form_hash,mode,section,raw,maximum,official_band,days_between,verified,first_attempt.
One observation per participant per model; preassign disjoint train/calibration/test groups before fitting.
No learner identities or individual rows written to output. Do not tune on test set.
"""
import argparse,csv,json,math,statistics,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from englishpro.exam_readiness import band_ok,rounded_band

def calibrate(rows):
    if not rows:raise ValueError('No observations')
    keys=('exam','profile','form_hash','mode','section','maximum');ident={k:rows[0][k] for k in keys};exam=ident['exam'];profile=ident['profile'];section=ident['section'];maximum=int(ident['maximum'])
    if (exam,profile) not in (('ielts','academic'),('ielts','academic-reading-b'),('toefl','ibt-2026')) or section not in ('reading','listening') or ident['mode'] not in ('preview','approved') or maximum<=0 or len(ident['form_hash'])!=64 or any(c not in '0123456789abcdef' for c in ident['form_hash']):raise ValueError('Invalid versioned model scope')
    groups={k:[] for k in ('train','calibration','test')};seen=set()
    for r in rows:
        if any(r[k]!=ident[k] for k in keys):raise ValueError('Do not mix forms, sections, modes or scales')
        pid=r['participant_id'].strip();raw=int(r['raw']);y=float(r['official_band']);days=int(r['days_between'])
        if not pid or pid in seen or r['split'] not in groups or r['verified']!='yes' or r['first_attempt']!='yes' or not 0<=days<=30 or not 0<=raw<=maximum or not band_ok(exam,y):raise ValueError('Invalid/duplicate participant, verification, score or timing')
        seen.add(pid);groups[r['split']].append((raw/maximum,y))
    counts={k:len(v) for k,v in groups.items()}
    if counts['train']<60 or counts['calibration']<30 or counts['test']<30:raise ValueError('Need >=60 train, 30 calibration, 30 independent test participants per form and section')
    train=groups['train'];xs,ys=zip(*train);xm,ym=statistics.mean(xs),statistics.mean(ys);den=sum((x-xm)**2 for x in xs)
    if den<=0 or max(xs)-min(xs)<.35:raise ValueError('Insufficient practice-score spread')
    slope=max(0,sum((x-xm)*(y-ym) for x,y in train)/den);intercept=ym-slope*xm
    low,high=(0,9) if exam=='ielts' else (1,6);predict=lambda x:max(low,min(high,intercept+slope*x))
    residuals=sorted(abs(y-predict(x)) for x,y in groups['calibration']);rank=math.ceil((len(residuals)+1)*.9);radius=residuals[min(rank,len(residuals))-1]
    test=groups['test'];mae=statistics.mean(abs(y-rounded_band(predict(x))) for x,y in test);baseline=statistics.mean(abs(y-rounded_band(ym)) for x,y in test);coverage=statistics.mean(abs(y-predict(x))<=radius+1e-12 for x,y in test)
    eligible=mae<=.5 and mae<baseline and coverage>=.85 and radius<=1.5
    return {'schema':1,**ident,'maximum':maximum,'status':'eligible_for_review' if eligible else 'rejected','counts':counts,'slope':slope,'intercept':intercept,'radius':radius,'train_min':min(xs),'train_max':max(xs),'metrics':{'mae':mae,'baseline_mae':baseline,'coverage':coverage},'method':'monotone linear regression + 90% split-conformal residual radius; independent holdout; operator review required'}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('csv');p.add_argument('--output',required=True);a=p.parse_args()
    with open(a.csv,newline='',encoding='utf-8-sig') as f:result=calibrate(list(csv.DictReader(f)))
    dest=Path(a.output);dest.write_text(json.dumps([result],indent=2)+'\n');print(json.dumps(result,indent=2));return 0 if result['status']=='eligible_for_review' else 2
if __name__=='__main__':raise SystemExit(main())
