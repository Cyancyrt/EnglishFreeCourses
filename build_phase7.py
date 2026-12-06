"""Build original, unreviewed fixed-form mock supplements. Requires eSpeak only for rebuilding media."""
import hashlib,json,random,subprocess,tempfile
from englishpro.core import ROOT,connect
from englishpro import toefl,ielts,toeic
from englishpro.learning import validate
import governance
R=random.Random(707)
items=[]; banks={e:{} for e in ('toefl','ielts','toeic')}
mods={'toefl':toefl,'ielts':ielts,'toeic':toeic}
def add(e,kind,skill,p):
    ident=f'p7-{len(items)+1:04d}';items.append(dict(id=ident,kind=kind,skill=skill,exam_scope=e.upper(),payload=p));return ident
def question(e,g,stem,**p):
    _,skill,typ=mods[e].TASKS[g]; ident=add(e,'exercise',skill,dict(title=stem[:150],unit=g,level='development',exercise_type=typ,stem=stem,**p));banks[e].setdefault(g,[]).append(ident);return ident
def mc(e,g,stem,correct,wrong,explanation,sid=None,audio_options=False):
    opts=[correct,*wrong];R.shuffle(opts);key=opts.index(correct)
    if audio_options: raise ValueError('Use audio-choice builder')
    return question(e,g,stem,options=opts,key=key,explanation=explanation,**({'stimulus_id':sid} if sid else {}))
def passage(e,g,title,text,visual=None):
    return add(e,'passage',mods[e].TASKS[g][1],dict(title=title,text=text,**({'visual':visual} if visual else {})))
def audio(e,g,title,text,visual=None):
    name=f'mock-{len(items)+1:04d}.wav';path=ROOT/'data/audio'/name
    with tempfile.TemporaryDirectory() as tmp:
        temp=__import__('pathlib').Path(tmp)/name
        subprocess.run(['espeak','-v','en-gb' if e=='ielts' else 'en-us','-s','150','-w',str(temp),text],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        if path.exists() and path.read_bytes()!=temp.read_bytes():raise ValueError('Media differs; use a new revision')
        if not path.exists():path.write_bytes(temp.read_bytes())
    return add(e,'transcript',mods[e].TASKS[g][1],dict(title=title,text=text,audio_path='data/audio/'+name,audio_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),audio_origin='Original synthetic eSpeak; mock draft',audio_voice='en-gb' if e=='ielts' else 'en-us',media_review='pending',**({'visual':visual} if visual else {})))
# Each scenario uses a distinct purpose, obstacle, remedy, and follow-up. Reused templates are disclosed.
SC=[('library orientation','reading room','a damaged projector','use the seminar room','a printed map'),('equipment training','workshop','a delayed delivery','borrow a demonstration kit','a safety checklist'),('community garden tour','garden','heavy rain','meet under the shelter','a planting guide'),('museum visit','museum','a faulty lift','use the west staircase','a route map'),('research briefing','laboratory','a calibration fault','use the backup sensor','a results sheet'),('staff induction','training hall','a scheduling conflict','move the opening session','an updated agenda'),('food market','market square','a water leak','relocate the produce stall','a vendor list'),('language class','classroom','an absent tutor','join the afternoon group','a practice worksheet'),('book launch','bookshop','a late shipment','display sample copies','an order form'),('recycling campaign','community centre','a broken collection vehicle','use the temporary depot','a sorting guide'),('design review','studio','a missing drawing','consult the digital model','a revision log'),('bike repair course','repair shop','a shortage of tools','work in pairs','a maintenance sheet'),('volunteer meeting','town hall','a room closure','meet in the reception area','a contact list'),('field survey','nature reserve','a blocked trail','follow the eastern route','a species checklist'),('customer service seminar','conference hall','a network outage','use printed case studies','a feedback form'),('warehouse inspection','loading bay','a faulty scanner','record stock manually','an inventory sheet'),('health information session','clinic','a delayed speaker','start with questions','an information leaflet'),('software demonstration','computer lab','an update failure','switch to the offline version','a setup guide'),('school exhibition','school hall','a missing display board','share the central stand','a program'),('travel workshop','visitor centre','a cancelled bus','use the local train','a timetable'),('finance presentation','meeting room','an unavailable chart','distribute the summary','a budget table'),('photography course','art room','poor lighting','move near the window','a camera guide'),('conference registration','hotel lobby','a printer fault','issue digital passes','a registration receipt'),('public lecture','auditorium','a microphone fault','move to the smaller room','a reading list'),('delivery planning','dispatch office','road repairs','choose the northern route','a delivery schedule'),('maintenance briefing','engineering office','a parts shortage','reschedule nonurgent work','a repair checklist'),('career fair','sports hall','a crowded entrance','open the side doors','an employer directory'),('science workshop','science centre','a power interruption','conduct the manual experiment','a procedure card'),('art exhibition','gallery','a damaged frame','show the work on a stand','an exhibition guide'),('office relocation','office','a missing key','contact building services','a floor plan'),('hotel training','hotel','a reservation error','check the manual register','a guest checklist'),('transport survey','station','a closed platform','redirect the observers','a survey sheet'),('product demonstration','showroom','an empty battery','connect the spare unit','a specification sheet'),('student orientation','campus','a closed corridor','follow the outdoor path','a campus map'),('quality audit','factory','a sensor warning','pause the test line','an inspection form'),('library stocktake','archive','a barcode error','compare the paper records','a stock list'),('public speaking course','lecture room','a recording failure','repeat the introduction','a reflection sheet'),('customer feedback review','service desk','an incomplete questionnaire','contact the respondent','a summary form'),('shipping workshop','port office','a missing label','print a replacement','a packing list'),('museum conservation talk','conservation room','high humidity','move the samples indoors','a condition report')]
DAYS=['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday']; TIMES=['nine','ten','eleven','two','three','four']
def context(e,g,i,n,listen=False,docs=1):
    event,place,problem,action,handout=SC[i%len(SC)];day=DAYS[(i//len(SC)+i)%6];time=TIMES[(i*3+i//6)%6]
    # unique topic strings, not numeric-only rephrasing
    lead=f'The {event} is scheduled for {day} at {time} in the {place}. Because of {problem}, the organizer has asked participants to {action}. They will receive {handout} after the session. Please confirm attendance before the event so that the organizer can prepare enough copies.'
    if listen:
        if g in ('p3','itp_long','ibt_conversation'):
            lead=f'Coordinator: Are you joining the {event} on {day}? Participant: Yes, what time should I arrive? Coordinator: At {time}, at the {place}. There is {problem}, so please {action}. Participant: Will we get any materials? Coordinator: Yes, {handout} after the session. Please confirm attendance beforehand.'
        sid=audio(e,g,event.title()+' audio',lead)
    else:
        if docs>1:
            lead=f'DOCUMENT 1 — Schedule\nThe {event} will take place on {day} at {time} in the {place}.\n\nDOCUMENT 2 — Update\nDue to {problem}, please {action}. Confirm attendance in advance.'+(f'\n\nDOCUMENT 3 — Follow-up\nParticipants will receive {handout} after the session.' if docs==3 else f' Participants will receive {handout} after the session.')
        sid=passage(e,g,event.title(),lead)
    choices=[(f'What is the planned day for the {event}?',day,[x for x in DAYS if x!=day][:3],f'The schedule specifies {day}.'),(f'Why must plans for the {event} change?',problem,[SC[(i+j)%len(SC)][2] for j in (1,2,3)],f'The reason given is {problem}.'),(f'What should participants at the {event} do?',action,[SC[(i+j)%len(SC)][3] for j in (1,2,3)],f'The organizer asks them to {action}.'),(f'What will participants receive after the {event}?',handout,[SC[(i+j)%len(SC)][4] for j in (1,2,3)],f'They will receive {handout}.'),(f'Why should participants confirm attendance for the {event}?','To allow the organizer to prepare enough materials',['To cancel the session','To change the venue','To request a refund'],'Confirmation helps the organizer prepare enough copies.')]
    # Documents have confirmation but no explicit reason; use location question instead.
    if docs>1 or listen:choices[4]=(f'Where is the {event} scheduled?',place,[SC[(i+j)%len(SC)][1] for j in (1,2,3)],f'The location stated is the {place}.')
    for stem,key,wrong,why in choices[:n]:
        wrong=list(dict.fromkeys(x for x in wrong if x!=key));wrong=(wrong+['Not specified','None of the listed locations','A different event'])[:3];mc(e,g,stem,key,wrong,why,sid)
# Reading/listening group builder, exact unique item counts; no duplicate question IDs.
def grouped(e,g,count,size,start,listen=False,docs=1):
    for j in range((count+size-1)//size):context(e,g,start+j,min(size,count-j*size),listen,docs)
# Short listening response options are audio-only where appropriate.
def response(e,g,count,offset=0):
    for i in range(count):
        event,place,problem,action,handout=SC[(i+offset)%len(SC)];day=DAYS[i%6];t=i%3
        if t==0: prompt=f'When is the {event}?';key=f'On {day}.';wrong=[f'At the {place}.',f'About {i+3} people.']
        elif t==1:prompt=f'Why was the {event} changed?';key=f'Because of {problem}.';wrong=[f'On {day}.',f'In the {place}.']
        else:prompt=f'What should we do at the {event}?';key=f'Please {action}.';wrong=[f'It was on {day}.',f'There are {i+3} copies.']
        opts=[key,*wrong];R.shuffle(opts)
        if g=='itp_short':
            sid=audio(e,g,event+' short exchange',f'Person one: {prompt} Person two: {key}');mc(e,g,f'What is the response about the {event}?',key,wrong+['The speaker does not respond.'],f'The reply is: {key}',sid)
        else:
            sid=audio(e,g,event+' response',prompt+' '+' '.join(f'{chr(65+j)}. {x}' for j,x in enumerate(opts)));question(e,g,'Listen to the question and choose the best response.',options=['A','B','C'],key=opts.index(key),explanation=f'The question is {prompt} The appropriate response is {key}',stimulus_id=sid)
# Grammar templates are original, with balanced key positions.
NOUNS=['report','schedule','invoice','contract','proposal','application','receipt','manual','brochure','estimate','survey','budget','order','notice','agenda','record','certificate','form','letter','statement','summary','checklist','directory','plan','chart','message','policy','request','guide','document']
VERBS=[('approve','approved','approving'),('review','reviewed','reviewing'),('submit','submitted','submitting'),('print','printed','printing'),('revise','revised','revising'),('check','checked','checking'),('update','updated','updating'),('complete','completed','completing'),('send','sent','sending'),('write','written','writing')]
def grammar(e,g,count):
    for i in range(count):
        noun=NOUNS[i%len(NOUNS)];v,past,ing=VERBS[i%10];j=i%5
        if g=='itp_error':
            chunks=[f'The {noun}',['have','are','were'][i%3],'been checked','by the coordinator.'];chunks[1]='have' if i%2==0 else 'were';mc(e,g,'Identify the incorrect segment: '+' | '.join(chunks),chunks[1],[chunks[0],chunks[2],chunks[3]],'A singular subject requires a singular auxiliary (has or was).')
        elif j==0:mc(e,g,f'The {noun} ___ on the desk now.','is',['are','be','were'],'The singular subject takes is in the present.')
        elif j==1:mc(e,g,f'Please remember ___ the {noun} before noon.',f'to {v}',[ing,past,v],'Remember to do something means not to forget a future action.')
        elif j==2:mc(e,g,f'The {noun} must be ___ by the supervisor.',past,[v,ing,v+'s'],'The passive requires a past participle.')
        elif j==3:mc(e,g,f'We will discuss the {noun} ___ the meeting tomorrow.','during',['since','between','among'],'During expresses the time within an event.')
        else:mc(e,g,f'The new {noun} is more detailed ___ the previous one.','than',['then','as','from'],'A comparative adjective takes than.')
# Start with existing objective banks only where convenient (IELTS & TOEIC Part 1/subjective).
for e,mod in mods.items():
    for g,ids in mod.BANK.items():
        if mod.TASKS[g][2] in ('essay','speaking') or (e=='ielts') or (e=='toeic' and g=='p1'):banks[e][g]=list(ids)
# ITP L1 bank; L2 uses a strict subset selected by blueprint, not calibrated.
response('toefl','itp_short',20);grouped('toefl','itp_long',15,3,5,True);grouped('toefl','itp_talk',15,3,20,True)
grammar('toefl','itp_structure',25);grammar('toefl','itp_error',15);grouped('toefl','itp_reading',50,5,0)
# iBT fixed-count reference form
for i,noun in enumerate(NOUNS):
    word=['report','schedule','invoice','contract','proposal','application','receipt','manual','brochure','estimate','survey','budget','order','notice','agenda','record','certificate','form','letter','statement','summary','checklist','directory','plan','chart','message','policy','request','guide','document'][i]
    # Give explicit contextual gloss rather than ambiguous partial word.
    gloss=['written account','list of planned times','bill for goods','binding agreement','suggested plan','formal request to join','proof of payment','instruction book','promotional booklet','approximate calculation','questionnaire study','spending plan','request for goods','public announcement','meeting topics','stored information','proof of achievement','document with fields','written correspondence','formal declaration','short account','list of tasks','list of contacts','intended course of action','graphical display','communicated note','official rule','act of asking','instructional reference','written file'][i]
    question('toefl','ibt_words',f'Complete the word ({gloss}): {word[:max(2,len(word)//2)]}___',key=[word],explanation=f'The complete word is {word}; it means {gloss}.')
grouped('toefl','ibt_daily',10,2,10);grouped('toefl','ibt_academic',10,5,14)
response('toefl','ibt_response',15,20);grouped('toefl','ibt_conversation',12,3,13,True);grouped('toefl','ibt_announcement',8,4,23,True);grouped('toefl','ibt_talk',12,4,28,True)
for i in range(10):
    tokens=['The',NOUNS[i],'will be',VERBS[i][1],'tomorrow.'];shuffled=tokens[:];R.shuffle(shuffled);question('toefl','ibt_sentence','Reconstruct a grammatical sentence using all tokens.',tokens=shuffled,key=[shuffled.index(t) for t in tokens],explanation=' '.join(tokens))
for i in range(4):
    text=f'Please {SC[30+i][3]} before the {SC[30+i][0]} begins.';sid=audio('toefl','ibt_repeat','Repeat the sentence',text);question('toefl','ibt_repeat','Listen and repeat the sentence as accurately as you can. Record locally or add reflection notes.',rubric=['Repeat the content accurately','Use clear pronunciation and rhythm'],stimulus_id=sid)
question('toefl','ibt_interview','Describe a time you learned a practical skill. Explain how you practiced it.',rubric=['Answer the question directly','Support with relevant detail','Speak clearly'])
# IELTS: 24 extra questions per reading profile and 28 listening items; existing pilot families retained.
for pre,start in [('ac',0),('gt',20)]:
    grouped('ielts',pre+'_mcq',16,4,start)
    for j in range(8):
        event,place,problem,action,handout=SC[start+j];sid=passage('ielts',pre+'_short',event+' details',f'The {event} takes place at the {place}. Participants will receive {handout}. They should {action}.');question('ielts',pre+'_short',f'Where does the {event} take place? Write the location.',key=[place,'the '+place],explanation=f'The location is the {place}.',stimulus_id=sid)
grouped('ielts','li_choice',28,4,4,True)
# TOEIC full-count distribution 6/25/39/30 and 30/16/29/25 combined passages.
for scene,correct,wrong in [('office','A window is visible behind the worker.',['A boat is floating in a harbour.','The room is filled with bicycles.','A person is climbing a ladder.']),('warehouse','Shelves contain several boxes.',['A woman is swimming.','The shelves contain flowers.','A train is at the platform.']),('cafe','A tray is being carried.',['A car is being washed.','A shelf is being painted.','Two people are playing tennis.'])]:
    opts=[correct,*wrong];R.shuffle(opts);sid=audio('toeic','p1',scene+' illustration — additional description',' '.join(f'{chr(65+j)}. {x}' for j,x in enumerate(opts)),{'kind':'scene','scene':scene});question('toeic','p1','Listen and choose the description that matches the illustration.',options=list('ABCD'),key=opts.index(correct),explanation=correct,stimulus_id=sid)
response('toeic','p2',25);grouped('toeic','p3',39,3,0,True);grouped('toeic','p4',30,3,20,True);grammar('toeic','p5',30)
for i in range(4):
    event,place,problem,action,handout=SC[10+i];sid=passage('toeic','p6',event+' memo',f'The {event} will take place [1] the {place}. Due to {problem}, the plan has been [2]. Please [3] attendance by email. We appreciate your [4].')
    for j,(key,wrong,why) in enumerate([('in',['between','since','during'],'In indicates the location.'),('changed',['change','changing','changes'],'The passive requires a past participle.'),('confirm',['confirmed','confirmation','confirms'],'The imperative requires the base verb.'),('cooperation',['cooperate','cooperative','cooperating'],'Your is followed by a noun.')],1):mc('toeic','p6',f'{event.title()} memo: complete blank [{j}].',key,wrong,why,sid)
grouped('toeic','p7_single',29,4,0);grouped('toeic','p7_double',10,5,10,docs=2);grouped('toeic','p7_triple',15,5,14,docs=3)
if __name__=='__main__':
    from academic_mock_content import refine
    refine(items)
    (ROOT/'data/phase7_items.json').write_text(json.dumps(items,ensure_ascii=False,indent=2),encoding='utf8')
    (ROOT/'data/mock_tasks.json').write_text(json.dumps(banks,indent=2),encoding='utf8')
    from englishpro.mock_seed import install
    with connect(ROOT/'output/content.sqlite') as db:governance.setup(db);install(db)
    print('New objects:',len(items));print({e:{g:len(v) for g,v in b.items()} for e,b in banks.items()})
