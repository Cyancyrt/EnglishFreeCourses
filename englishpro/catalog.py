"""Live governance-aware catalog. Never return private keys or listening transcripts."""
import hashlib,json,sqlite3
from pathlib import Path
from .core import ROOT,connect
TRACKS=[{'id':'TOEFL','title':'TOEFL','subtitle':'Academic readiness','profiles':['ITP','iBT 2026'],'skills':['reading','listening','grammar','writing','speaking']},{'id':'IELTS','title':'IELTS','subtitle':'Global communication','profiles':['Academic','General Training'],'skills':['reading','listening','writing','speaking']},{'id':'TOEIC','title':'TOEIC','subtitle':'Workplace English','profiles':['Listening & Reading','Speaking','Writing'],'skills':['reading','listening','grammar','writing','speaking']}]
KINDS=('exercise','lesson','passage','transcript','prompt','question','pronunciation','pos_lexicon','sentence','vocabulary','collocation','idiom','phrasal_verb','confused_word','verb_form','lexical')
PUBLIC_FIELDS={'exercise':('title','stem','exercise_type','options','left','right','tokens','rubric','stimulus_id','unit','level','select_count'),'lesson':('title','body','text','example','cefr','unit','level'),'passage':('title','text','visual'),'transcript':('title','visual','audio_origin','audio_voice','media_review','audio_license','audio_attribution','audio_rights_evidence_url'),'question':('stem','options','stimulus_id'),'prompt':('prompt','rubric','official_scoring'),'pronunciation':('word','arpabet','syllables','variant'),'pos_lexicon':('word','pos_tag'),'sentence':('text','sentence','language'),'vocabulary':('word','term','definition','example','meaning','topic','level','part_of_speech'),'collocation':('headword','kind','level','group','collocation','meaning','example'),'idiom':('idiom','meaning','level','register','topic','example','similar'),'phrasal_verb':('phrasal_verb','level','type','meaning','synonyms','example'),'confused_word':('pair','level','word','part_of_speech','meaning','example','tip'),'verb_form':('verb','third_person','past_simple','past_participle','ing_form','irregular','level','meaning'),'lexical':('record_type','lmf_xml')}

def fingerprint(row):
    return hashlib.sha256(row['fingerprint'].encode()).hexdigest()

def safe_item(row,mode):
    p=json.loads(row['payload_json']);kind=row['kind']; data={k:p[k] for k in PUBLIC_FIELDS.get(kind,('title','word','text','definition','example')) if k in p}
    if kind=='transcript' and p.get('audio_path') and p.get('audio_sha256'): data['media_url']='/api/media/'+row['id']
    out={'id':row['id'],'kind':kind,'skill':row['skill'],'exam_scope':row['exam_scope'],'payload':data,'review_status':'pending_preview' if mode=='preview' else 'approved','revision':fingerprint(row),'origin':row['origin']}
    for key in ('license','attribution','source_url'):
        if row[key]: out[key]=row[key]
    return out

class Catalog:
    def __init__(self,path,mode): self.path=Path(path);self.mode=mode
    def _draft_sql(self):
        table='draft_items' if self.mode=='preview' else 'reviewed_drafts'
        return f"SELECT d.id,d.kind,d.skill,d.exam_scope,d.payload_json,d.origin,NULL license,NULL attribution,NULL source_url,t.fingerprint FROM {table} d JOIN review_targets t ON t.target_type='draft' AND t.target_id=d.id"
    def _raw_sql(self):
        return "SELECT c.id,c.kind,c.skill,c.exam_scope,c.payload_json,c.source_id origin,c.license,c.attribution,c.source_url,t.fingerprint FROM reviewed_content c JOIN review_targets t ON t.target_type='raw' AND t.target_id=c.id"
    def rows(self,db):
        yield from db.execute(self._draft_sql()+' ORDER BY d.id')
        if self.mode=='approved':
            # Candidate IDs come from the indexed review log, avoiding a full raw-corpus scan.
            for candidate in db.execute("SELECT DISTINCT target_id FROM review_events WHERE target_type='raw' AND decision='approved'"):
                r=db.execute(self._raw_sql()+' WHERE c.id=?',(candidate[0],)).fetchone()
                if r:yield r
    def get_row(self,db,item_id):
        r=db.execute(self._draft_sql()+' WHERE d.id=?',(item_id,)).fetchone()
        if not r and self.mode=='approved' and db.execute("SELECT 1 FROM review_events WHERE target_type='raw' AND target_id=? AND decision='approved' LIMIT 1",(item_id,)).fetchone(): r=db.execute(self._raw_sql()+' WHERE c.id=?',(item_id,)).fetchone()
        return r
    def get(self,item_id):
        with connect(self.path,True) as db:
            row=self.get_row(db,item_id)
            if not row:return None
            result=safe_item(row,self.mode)
            stimulus=result['payload'].get('stimulus_id')
            if stimulus:
                linked=self.get_row(db,stimulus)
                if linked:result['stimulus']=safe_item(linked,self.mode)
                else:return None
            return result
    def list(self,q='',track='',skill='',kind='',offset=0,limit=24):
        q=q.casefold().strip();result=[]
        with connect(self.path,True) as db:
            for r in self.rows(db):
                if track and r['exam_scope'] not in (track,'shared','unassigned'):continue
                if skill and skill!=r['skill']:continue
                if kind and kind!=r['kind']:continue
                item=safe_item(r,self.mode)
                # Search public fields only (no keys, explanations, transcripts).
                if q and q not in json.dumps(item['payload'],ensure_ascii=False).casefold():continue
                result.append(item)
        result.sort(key=lambda x:x['id']);return {'items':result[offset:offset+limit],'total':len(result),'offset':offset,'limit':limit}
    def counts(self):
        counts={};tracks={t['id']:0 for t in TRACKS}
        with connect(self.path,True) as db:
            groups=(db.execute('SELECT kind,exam_scope,count(*) AS n FROM draft_items GROUP BY kind,exam_scope') if self.mode=='preview' else ({'kind':r['kind'],'exam_scope':r['exam_scope'],'n':1} for r in self.rows(db)))
            for r in groups:
                counts[r['kind']]=counts.get(r['kind'],0)+r['n']
                for t in tracks:
                    if r['exam_scope'] in ('shared','unassigned',t):tracks[t]+=r['n']
            candidates=db.execute('SELECT count(*) FROM starter_words').fetchone()[0] if self.mode=='preview' else 0
        return {'kinds':counts,'tracks':tracks,'total':sum(counts.values()),'vocabulary_candidates':candidates}
    def vocabulary(self,q='',offset=0,limit=24):
        from .dictionary import word_senses, available, normalize
        from .vocab_guide import notes
        from .pronunciation import ipa_variants, audio_url
        from .word_enrichment import enrichment
        if self.mode!='preview':return {'items':[],'total':0,'note':'Approved lexical records are available through the library.'}
        with connect(self.path,True) as db:
            q=normalize(q);filt='WHERE instr(lower(word),?)>0';total=db.execute('SELECT count(*) FROM starter_words '+filt,(q,)).fetchone()[0]
            words=db.execute('SELECT * FROM starter_words '+filt+" ORDER BY CASE WHEN lower(word)=? THEN 0 WHEN instr(lower(word),?)=1 THEN 1 ELSE 2 END, CASE WHEN topic='frequency_candidate' THEN 1 ELSE 0 END, word LIMIT ? OFFSET ?",(q,q,q,limit,offset)).fetchall();items=[]
            has_dict=available(db)
            for w in words:
                entries=db.execute("SELECT c.kind,c.payload_json,c.license,c.attribution,c.source_url FROM learning_catalog l JOIN content c ON c.id=l.content_id WHERE l.lookup_key=? AND c.kind IN ('pronunciation','pos_lexicon') ORDER BY c.id LIMIT 20",(w['word'],)).fetchall()
                count=db.execute('SELECT sense_count FROM ep_dict_words WHERE word=?',(w['word'],)).fetchone() if has_dict else None
                items.append({'word':w['word'],'topic':w['topic'],'status':'pending','cefr':None,'learner_notes':notes(w['word']),'sense_count':count[0] if count else 0,'senses':word_senses(db,w['word'],-1 if q and w['word']==q else 4) if has_dict else [],'entries':[{'kind':e['kind'],'payload':json.loads(e['payload_json']),'license':e['license'],'attribution':e['attribution'],'source_url':e['source_url']} for e in entries]})
        for item in items:
            item['ipa']=ipa_variants([e['payload'].get('arpabet') for e in item['entries'] if e['kind']=='pronunciation']);item.update(enrichment(item['word']));item['audio_url']=audio_url(item['word'])
        return {'items':items,'total':total,'offset':offset,'limit':limit}
    def media(self,item_id):
        with connect(self.path,True) as db:r=self.get_row(db,item_id)
        if not r or r['kind']!='transcript':return None
        p=json.loads(r['payload_json']);path=(ROOT/p.get('audio_path','')).resolve()
        if not any(path.is_relative_to(ROOT/'data'/d) for d in ('audio','imported_media')) or not path.is_file() or path.suffix.lower()!='.wav' or path.stat().st_size>50*1024*1024:return None
        if hashlib.sha256(path.read_bytes()).hexdigest()!=p.get('audio_sha256'):return None
        return path
