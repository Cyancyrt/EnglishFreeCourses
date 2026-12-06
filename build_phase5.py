"""Original IELTS pilot content, fabricated numerical data and synthetic listening. No official items copied."""
import json,hashlib,subprocess,tempfile
from pathlib import Path
from englishpro.core import ROOT,connect
from englishpro.ielts_seed import install
import governance

def build():
    items=[];bank={}
    def add(kind,skill,payload):
        ident=f'p5-{len(items)+1:03d}';items.append(dict(id=ident,kind=kind,skill=skill,exam_scope='IELTS',payload=payload));return ident
    def q(group,skill,typ,stem,**kw):
        ident=add('exercise',skill,dict(title=stem[:150],unit=group,level='development',exercise_type=typ,stem=stem,**kw));bank.setdefault(group,[]).append(ident);return ident
    def mc(group,skill,stem,options,key,exp,sid):return q(group,skill,'mcq',stem,options=options,key=key,explanation=exp,stimulus_id=sid)
    def gap(group,skill,stem,key,exp,sid,typ='cloze'):return q(group,skill,typ,stem,key=[key],explanation=exp,stimulus_id=sid)
    def match(group,skill,stem,left,right,key,exp,sid):return q(group,skill,'matching',stem,left=left,right=right,key=key,explanation=exp,stimulus_id=sid)
    def multi(group,skill,stem,options,key,exp,sid):return q(group,skill,'multi_select',stem,options=options,key=key,select_count=len(key),explanation=exp,stimulus_id=sid)
    def passage(title,text,skill='reading',visual=None):return add('passage',skill,dict(title=title,text=text,**({'visual':visual} if visual else {})))
    def audio(title,text,visual=None):
        name=f'ielts-{len(items)+1:03d}.wav';p=ROOT/'data/audio'/name
        # Never overwrite an installed stimulus with changed bytes. Generate and compare first.
        with tempfile.TemporaryDirectory() as tmp:
            candidate=Path(tmp)/name
            subprocess.run(['espeak','-v','en-gb','-s','145','-w',str(candidate),text],check=True)
            if p.exists() and p.read_bytes()!=candidate.read_bytes():raise ValueError('Existing audio differs; use a new revision and media ID instead: '+name)
            if not p.exists():p.write_bytes(candidate.read_bytes())
        return add('transcript','listening',dict(title=title,text=text,audio_path='data/audio/'+name,audio_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),audio_origin='synthetic eSpeak; original text',audio_voice='en-gb',media_review='pending',**({'visual':visual} if visual else {})))
    tf=['True','False','Not Given'];yn=['Yes','No','Not Given']
    # Academic: original synthetic research scenario, not factual scientific claims.
    a=passage('Testing shade in a town square','A. A hypothetical urban-design study compared three identical benches in a town square. One was uncovered, one was under a fabric canopy, and one was beneath a tree. Sensors measured surface temperature at noon on six sunny days.\n\nB. The canopy bench averaged 29 degrees Celsius, the tree bench 27, and the uncovered bench 38. The researchers recorded temperature only; they did not survey visitors.\n\nC. The authors argue that planners should test shade designs locally before installing them across an entire city. They caution that six days of observations cannot establish performance in winter. They suggest repeating the study during other seasons.')
    mc('ac_mcq','reading','What was the principal measured outcome?',['Visitor satisfaction','Surface temperature','Air pollution','Installation cost'],1,'Paragraph A identifies surface temperature as the outcome.',a)
    multi('ac_multiple','reading','Choose TWO features of the study design.',['Measurements at noon','A survey of visitors','Six sunny days','A winter experiment','Different bench materials'],[0,2],'A states noon and six sunny days; B explicitly rules out surveys.',a)
    for stem,k,e in [('The tree bench had the lowest average temperature.',0,'27 was the lowest value.'),('The study included a survey of visitors.',1,'B says visitors were not surveyed.'),('The canopy was made in the same town.',2,'The origin of the canopy is not supplied.')]:mc('ac_information','reading',stem,tf,k,e,a)
    for stem,k,e in [('The authors favor local testing before city-wide installation.',0,'C explicitly recommends this.'),('The authors believe six sunny days prove winter performance.',1,'C says the opposite.'),('The authors prefer trees to canopies in all cities.',2,'No universal preference is expressed.')]:mc('ac_views','reading',stem,yn,k,e,a)
    mc('ac_locate','reading','Which paragraph mentions a limitation concerning other seasons?',['A','B','C'],2,'C discusses winter and seasonal replication.',a)
    match('ac_headings','reading','Match each paragraph with its main heading.',['A','B','C'],['Results from the sensors','Design of the comparison','Limits and further testing'],[1,0,2],'A describes methods; B results; C limitations and next steps.',a)
    match('ac_features','reading','Match each bench with its average surface temperature.',['Canopy','Tree','Uncovered'],['38°C','29°C','27°C'],[1,2,0],'B supplies all three temperatures.',a)
    match('ac_endings','reading','Match the sentence beginnings to their endings.',['The sensors measured','The researchers did not','The authors recommend'],['survey visitors.','local testing.','surface temperature.'],[2,0,1],'These completions follow A, B and C.',a)
    gap('ac_sentence','reading','Complete using ONE WORD from the passage: Sensors measured temperatures at ___.','noon','A specifies noon.',a)
    gap('ac_summary','reading','Complete the result note with ONE NUMBER: uncovered bench average ___ degrees Celsius.','38','B gives 38.',a)
    gap('ac_short','reading','Answer using ONE WORD from the passage: What season cannot be assessed from the six-day study?','winter','C names winter.',a,'short_answer')
    # Academic diagram: accessible schematic with explicit missing label.
    d=passage('A simple water collection system','In this hypothetical design, rain travels from a roof through a gutter to a filter. The filter removes debris before water enters a storage tank. A tap allows water to be drawn from the tank.',visual={'kind':'flow','labels':['Roof','Gutter','[A]','Storage tank','Tap']})
    gap('ac_diagram','reading','Label A using ONE WORD from the passage.','filter','The filter lies between gutter and tank.',d)
    # General Training: everyday and workplace sources, different bank.
    g=passage('Riverside community centre: notices','A. Membership desk: The desk is open Monday to Friday from 9 a.m. to 5 p.m. New members must bring photo identification. A replacement membership card costs five pounds.\n\nB. Workshop room: Bookings must be made online at least two days ahead. Participants may cancel without charge until noon on the day before the workshop. Tools are provided, but participants must bring gloves.\n\nC. Volunteer team: Volunteers meet at the east entrance on Saturdays at 10 a.m. The coordinator recommends comfortable shoes. Volunteers receive a free lunch; transport costs are not reimbursed. The coordinator thinks a short induction is more useful than a lengthy manual.')
    mc('gt_mcq','reading','Where should volunteers meet?',['The membership desk','The east entrance','The workshop room','The car park'],1,'C names the east entrance.',g)
    multi('gt_multiple','reading','Choose TWO things participants in workshops must arrange or bring.',['Book online in advance','Bring their own tools','Bring gloves','Pay a cancellation fee at all times','Bring lunch'],[0,2],'B requires online advance booking and gloves.',g)
    for stem,k,e in [('A replacement card costs five pounds.',0,'A gives this price.'),('The membership desk opens on Sundays.',1,'A specifies Monday to Friday.'),('The workshop room has twelve seats.',2,'No capacity is stated.')]:mc('gt_information','reading',stem,tf,k,e,g)
    for stem,k,e in [('The coordinator prefers a short induction to a long manual.',0,'C expresses this preference.'),('The coordinator recommends uncomfortable shoes.',1,'C recommends comfortable shoes.'),('The coordinator believes every volunteer should cycle.',2,'No travel preference is expressed.')]:mc('gt_views','reading',stem,yn,k,e,g)
    mc('gt_locate','reading','Which notice specifies a deadline for free cancellation?',['A','B','C'],1,'B describes cancellation by noon the previous day.',g)
    match('gt_headings','reading','Match each notice to its main heading.',['A','B','C'],['Joining the centre','Helping at the centre','Reserving workshop space'],[0,2,1],'A membership, B workshop booking, C volunteering.',g)
    match('gt_features','reading','Match each activity with the relevant requirement.',['New membership','Workshop attendance','Volunteer meeting'],['Bring gloves','Bring photo identification','Arrive at the east entrance'],[1,0,2],'The three notices supply these requirements.',g)
    match('gt_endings','reading','Match the sentence beginnings to their endings.',['New members must','Participants may cancel','Volunteers receive'],['a free lunch.','bring photo identification.','without charge before the deadline.'],[1,2,0],'These statements paraphrase A, B and C.',g)
    gap('gt_sentence','reading','Complete with ONE WORD: Workshop bookings must be made ___.','online','B says online.',g)
    gap('gt_summary','reading','Complete the volunteer note with ONE WORD: comfortable ___ recommended.','shoes','C recommends comfortable shoes.',g)
    gap('gt_short','reading','Answer with ONE WORD: On which day do volunteers meet?','Saturdays','C says Saturdays.',g,'short_answer')
    d=passage('Parcel collection instructions','Take your collection code to reception first. Next, a staff member checks identification. Then proceed to the collection counter to receive your parcel.',visual={'kind':'flow','labels':['Reception','[A] check','Collection counter']})
    gap('gt_diagram','reading','Label A using ONE WORD from the instructions.','identification','Identification is checked between reception and the collection counter.',d)
    # Four listening contexts, separate audio and visual prompt.
    l=audio('Part 1 · class booking','Caller: I would like to reserve a pottery class. Receptionist: The Tuesday class is full, but there is space on Thursday. It begins at seven. The fee is twelve pounds. Please bring an apron. Caller: Thursday is fine. Receptionist: Your booking reference is Cedar.')
    gap('li_form','listening','Booking form: Class day ___ (ONE WORD).','Thursday','The receptionist offers Thursday.',l)
    gap('li_form','listening','Booking form: Reference ___ (ONE WORD).','Cedar','The reference is Cedar.',l)
    gap('li_short','listening','What should the caller bring? ONE WORD.','apron','The caller should bring an apron.',l,'short_answer')
    mc('li_choice','listening','Why is the caller offered Thursday?',['Tuesday is full','Thursday costs less','The teacher is absent','Tuesday starts late'],0,'Tuesday has no space.',l)
    l=audio('Part 2 · visitor centre orientation','Welcome to the visitor centre. From the entrance, the information desk is straight ahead. The café is to your left, while the gift shop is on your right. The toilets are behind the information desk. The café closes at four and the shop closes at five.',{'kind':'grid','headers':['Left','Centre','Right'],'rows':[['','Toilets',''],['A','Information desk','B'],['','Entrance','']]})
    gap('li_map','listening','Look at the plan. Label A using ONE WORD.','café','The café is on the left.',l)
    gap('li_map','listening','Look at the plan. Label B using NO MORE THAN TWO WORDS.','gift shop','The gift shop is on the right.',l)
    # accept accentless variant
    items[-2]['payload']['key'].append('cafe')
    match('li_match','listening','Match each facility to its location.',['Café','Gift shop','Toilets'],['Behind the information desk','Right of the entrance','Left of the entrance'],[2,1,0],'The speaker gives all three locations.',l)
    l=audio('Part 3 · project planning','Student one: We need to choose a topic for our class project. Student two: I suggest a survey of bicycle use. Student one: Good idea, but we should interview commuters as well. Student two: Let us do that on Wednesday. We can present the results next Monday. Student one: I will prepare the charts.')
    multi('li_multiple','listening','Choose TWO activities agreed by the students.',['Survey bicycle use','Interview commuters','Build a bicycle','Present on Wednesday','Prepare a video'],[0,1],'They agree to survey and interview.',l)
    gap('li_sentence','listening','Complete the sentence with ONE WORD: They plan to interview commuters on ___.','Wednesday','Wednesday is the interview day.',l)
    l=audio('Part 4 · sample storage','In this training scenario, samples are collected in clean glass containers. Each container is labeled with the collection date. Samples must then be stored in a cool room. The supervisor checks the labels before the samples are sent for analysis.')
    gap('li_form','listening','Process note: label each container with the collection ___ (ONE WORD).','date','The date is recorded on each container.',l)
    gap('li_sentence','listening','Samples are stored in a ___ room. ONE WORD.','cool','The speaker specifies a cool room.',l)
    gap('li_short','listening','Who checks the labels? ONE WORD.','supervisor','The supervisor checks labels.',l,'short_answer')
    # Original visual data: three task 1 forms, clearly fictional.
    wr1=['Task achievement: give an overview and accurate comparisons or stages.','Coherence and cohesion: organize paragraphs and link ideas.','Lexical resource: use appropriate, precise vocabulary.','Grammatical range and accuracy: use varied, controlled sentences.']
    wr2=['Task response: address the question and support a clear position.','Coherence and cohesion: group ideas logically and connect them.','Lexical resource: choose precise, appropriate vocabulary.','Grammatical range and accuracy: check varied sentence structures.']
    letter=['Task achievement: explain the purpose and cover all requested points in an appropriate tone.',*wr1[1:]]
    sp=['Fluency and coherence: develop connected answers without excessive hesitation.','Lexical resource: use relevant words and paraphrase when needed.','Grammatical range and accuracy: use clear and varied structures.','Pronunciation: aim for intelligibility, stress and rhythm.']
    for title,visual,stem in [('Library visits',{'kind':'bar','unit':'Visits (thousands)','labels':['2022','2023','2024','2025'],'values':[20,32,28,45]},'Summarise the chart, identify the main trends and compare the figures where relevant.'),('Transport modes',{'kind':'grid','headers':['Mode','Town A (%)','Town B (%)'],'rows':[['Bus','35','25'],['Car','40','55'],['Cycle','25','20']]},'Summarise the table, select important features and make relevant comparisons.'),('Paper recycling process',{'kind':'flow','labels':['Collect used paper','Sort','Mix with water','Screen pulp','Press and dry','New sheets']},'Describe the sequence of stages in the diagram and provide an overview.' )]:
        sid=passage(title,'Original illustrative data or process, created for this practice exercise; not official IELTS material.','writing',visual)
        q('ac_w1','writing','essay',stem+' Write at least 150 words (suggested 20 minutes).',stimulus_id=sid,rubric=wr1)
    for stem in ['Your apartment has a leaking pipe. Write to the property manager. Describe the problem, explain its effect and request a repair.','A friend will visit your town. Write a letter suggesting places to visit, explaining transport and offering to meet.','You left a bag at a training centre. Write to the centre. Describe the bag, explain when you were there and ask how to collect it.']:
        q('gt_w1','writing','essay',stem+' Write at least 150 words (suggested 20 minutes).',rubric=letter)
    for group,stems in [('ac_w2',['Some universities require students to complete a community project. Discuss advantages and disadvantages and give your view.','Some people believe cities should spend more on public parks than road expansion. To what extent do you agree?']),('gt_w2',['Some people prefer buying used goods rather than new ones. Discuss the benefits and drawbacks and give your opinion.','Some employers favor working from home for flexibility, while others prefer office-based work for collaboration. Discuss both views and give your opinion.'])]:
        for stem in stems:q(group,'writing','essay',stem+' Write at least 250 words (suggested 40 minutes).',rubric=wr2)
    for group,stems in [('sp1',['Do you enjoy cooking? What meals do you usually prepare? Has your routine changed?','Where do you live? What do you like about the area? Would you change anything?']),('sp2',['Describe a useful skill you learned. Say what it was, how you learned it, who helped you, and why it is useful. Prepare for one minute, then speak for one to two minutes.','Describe a memorable journey. Say where you went, how you travelled, what happened and why you remember it. Prepare for one minute, then speak for one to two minutes.']),('sp3',['How can schools help learners develop practical skills? Compare learning from teachers and learning from experience.','Why do transport choices differ between cities? Discuss how governments might encourage sustainable travel.'])]:
        for stem in stems:q(group,'speaking','speaking',stem+' Speak aloud and save reflection notes; recording is optional.',rubric=sp)
    for skill,title,body in [('reading','IELTS evidence and views','Distinguish factual contradictions from absence of evidence. For Yes/No/Not Given, evaluate the writer’s stated claims, not your own knowledge.'),('reading','Matching and completion','Scan for paragraph purpose and details, then check instructions. Copy exact words where required; do not exceed the specified limit.'),('listening','Listening across four contexts','Predict the required answer type before listening. Notice corrections, locations and spelling. The real listening test is played once; practice audio may be replayed.'),('writing','Academic visual description','Identify units and main features, give an overview, and support it with selected accurate comparisons. Avoid adding unsupported causes.'),('writing','General Training letters','Choose tone according to the recipient. State the purpose, cover all requested points and close appropriately.'),('writing','Writing Task 2 argument','Develop a clear position using reasons and examples. In official scoring Task 2 is weighted twice as much as Task 1; self-review here is unscored.'),('speaking','Three-part speaking','Answer familiar questions directly, use a short plan for a long turn, and support abstract discussion with examples. Practise clarity, not memorised scripts.')]:
        add('lesson',skill,dict(title=title,unit='IELTS preparation',level='development',body=body))
    return items,bank
if __name__=='__main__':
    items,bank=build();(ROOT/'data/phase5_items.json').write_text(json.dumps(items,ensure_ascii=False,indent=2),encoding='utf8');(ROOT/'data/ielts_tasks.json').write_text(json.dumps(bank,indent=2),encoding='utf8')
    with connect(ROOT/'output/content.sqlite') as db:db.execute('BEGIN IMMEDIATE');governance.setup(db);install(db)
    print(len(items),sum(map(len,bank.values())),len(bank))
