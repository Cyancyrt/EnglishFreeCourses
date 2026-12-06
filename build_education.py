"""Build original, deterministic draft lessons and practice. Requires eSpeak for WAV regeneration.
No content is an official exam question or a calibrated item. Never auto-approve.
"""
import csv, json, pathlib, random, subprocess, hashlib, shutil, sqlite3, re
ROOT=pathlib.Path(__file__).resolve().parent
DATA=ROOT/'data'
LESSONS=[
('grammar','Articles','Use a or an for a singular countable noun introduced for the first time. Use the when the listener can identify the noun. Choose a/an by sound, not spelling.','An hour passed before a university student arrived.'),
('grammar','Present perfect','Use have or has plus the past participle to connect a past event to the present. A finished past time such as yesterday normally calls for the simple past.','I have completed the task; I submitted the form yesterday.'),
('grammar','Relative clauses','A defining relative clause identifies the noun. A non-defining clause adds extra information and is separated by commas.','The lab that opened in May is closed today.'),
('grammar','Modal verbs','Modal verbs take the base form of a verb. Must expresses strong obligation; might expresses possibility.','You must register before Friday; the schedule might change.'),
('grammar','Comparatives','Use -er for many short adjectives and more with longer adjectives. Compare like with like.','This route is shorter but more expensive than the other route.'),
('grammar','Parallel structure','Items in a coordinated list should follow the same grammatical pattern.','The course teaches reading, writing, and speaking.'),
('grammar','Reported speech','When reporting a previous statement, tense and time references may change depending on the reporting context.','She said she would arrive the next day.'),
('grammar','Gerunds and infinitives','Some verbs take an -ing complement and others take to plus a base verb. Learn the pattern with the verb.','They avoided driving and decided to walk.'),
('vocabulary','Word families','Learn related forms together and choose the form required by the sentence.','The analysis was useful; the team analyzed the results.'),
('vocabulary','Collocations','Learn common combinations rather than translating word by word.','Make a decision; conduct a survey.'),
('vocabulary','Context clues','Use definitions, contrasts and examples in nearby sentences to infer meaning. Verify your inference when possible.','Unlike the crowded hall, the courtyard was spacious.'),
('vocabulary','Workplace language','Distinguish requests, obligations, and updates in business correspondence.','Please confirm receipt of the invoice by Monday.'),
('reading','Evidence and inference','An inference must be supported by details in the text. Avoid conclusions that require facts outside the passage.','A falling attendance count does not prove that a course is unpopular.'),
('reading','Reference words','Identify the noun or idea that a pronoun refers to by checking number, meaning and context.','The researchers revised the survey because it was too long.'),
('reading','Scanning','Look for a specific fact using headings, dates and key terms. Read the surrounding sentence to verify it.','Find the deadline, then check whether it is for registration or payment.'),
('reading','Author purpose','Identify whether the author mainly informs, persuades, explains or requests action.','A notice about a new opening time primarily informs readers.'),
('listening','Numbers and dates','Listen to the complete expression, including units, corrections and contrasts.','The fee is fifteen dollars, not fifty.'),
('listening','Signposting','Words such as first, however and finally signal the structure of a talk.','First we will review the results; then we will discuss the causes.'),
('listening','Note taking','Write short keywords, arrows, dates and numbers rather than transcribing every word.','Room 4 → Room 6; time unchanged.'),
('writing','Formal email','State your purpose early, give the necessary details and finish with a clear request or next step.','Could you confirm whether the room is available on Friday?'),
('writing','Comparing data','Describe the main pattern before selecting key comparisons. Do not invent reasons absent from the data.','Sales rose in June, while returns remained stable.'),
('speaking','Intelligibility','Use clear word stress and pauses between meaningful groups. Aim for intelligibility rather than imitation of an accent.','We need to finish the report / before the meeting.'),
]
# Each record: title, organization/person, activity, day, place, reason, required action.
READ=[
('Research poster','The biology department','poster session','Monday','Room 12','a projector repair','bring a printed summary'),
('Museum survey','The city museum','visitor survey','Tuesday','the entrance hall','a gallery renovation','complete a short questionnaire'),
('Solar panels','The engineering club','solar panel demonstration','Wednesday','the north courtyard','roof maintenance','wear closed shoes'),
('River study','The geography team','water sampling trip','Thursday','the east riverbank','a bridge inspection','bring a reusable bottle'),
('Archive records','The history department','archive orientation','Friday','the main archive','a catalog update','show a student card'),
('Urban trees','The ecology group','tree identification walk','Saturday','the central park','a path repair','download the route map'),
('Campus transport','The student council','transport consultation','Sunday','the student centre','a bus timetable change','submit one suggestion'),
('Lab safety','The chemistry department','safety briefing','Monday','Laboratory 3','a new ventilation system','read the safety guide'),
('Digital resources','The university library','database tutorial','Tuesday','the media room','a software upgrade','create a library account'),
('Community garden','The local council','planting workshop','Wednesday','the community garden','a water supply inspection','bring gardening gloves'),
('Public market','The market association','vendor meeting','Thursday','the town hall','a stall layout change','check the revised plan'),
('Cycling route','The transport office','cycling route review','Friday','the civic centre','a road closure','mark hazards on a map'),
('Recycling scheme','The waste team','recycling information session','Saturday','the west hall','a collection schedule change','bring an example of packaging'),
('Housing advice','The housing office','tenant seminar','Sunday','the community library','an office relocation','reserve a seat'),
('Health centre','The community clinic','appointment information session','Monday','the waiting area','a booking system update','check contact details'),
('Water conservation','The utilities department','water conservation workshop','Tuesday','the exhibition room','a meter replacement project','bring a recent bill'),
('Local art','The arts committee','exhibition preview','Wednesday','the south gallery','a lighting adjustment','collect a visitor badge'),
('Language exchange','The language club','conversation session','Thursday','the cafe upstairs','a room reservation conflict','prepare a discussion topic'),
('Inventory count','The warehouse team','inventory check','Friday','Storage Area B','a barcode system update','scan the shelf labels'),
('Customer support','The service manager','support training','Saturday','the training room','a new ticketing system','review the user manual'),
('Product samples','The sales team','sample review','Sunday','the showroom','a delayed shipment','confirm the sample list'),
('Travel expenses','The finance department','expense briefing','Monday','Meeting Room 2','a policy revision','bring expense receipts'),
('Software rollout','The IT department','software demonstration','Tuesday','the computer lab','a security patch','back up work files'),
('Supplier meeting','The purchasing team','supplier discussion','Wednesday','the boardroom','a contract renewal','prepare a price comparison'),
('Staff induction','The personnel office','induction session','Thursday','the reception area','a new access procedure','bring identification'),
('Fire drill','The safety officer','evacuation briefing','Friday','the loading area','a stairwell inspection','review the emergency map'),
('Annual report','The communications team','report review','Saturday','Conference Room C','a printing deadline change','submit final corrections'),
]
LISTEN=[
('Lecture recording','The physics lecturer','lecture recording review','Tuesday','Studio 1','a microphone fault','bring the lecture notes'),
('Field trip','The course coordinator','field trip briefing','Wednesday','the bus stop','a vehicle inspection','bring the consent form'),
('Peer tutoring','The tutoring centre','tutor introduction','Thursday','the study lounge','a timetable clash','bring a practice question'),
('Statistics class','The mathematics tutor','statistics clinic','Friday','Room 8','a network outage','download the worksheet'),
('Lab samples','The laboratory assistant','sample collection','Saturday','the preparation room','a refrigerator repair','label each container'),
('Student fair','The activities office','club fair','Sunday','the sports hall','a weather warning','check the booth number'),
('Thesis workshop','The graduate office','thesis workshop','Monday','Seminar Room D','a guest speaker delay','prepare an outline'),
('Book return','The library assistant','book return appointment','Tuesday','the returns desk','a scanning fault','bring the borrowed books'),
('Language lecture','The visiting lecturer','language lecture','Wednesday','Auditorium 2','a seating adjustment','arrive ten minutes early'),
('Pool lessons','The recreation centre','swimming class','Thursday','the indoor pool','an outdoor pool repair','bring a swim cap'),
('Cooking class','The community kitchen','cooking lesson','Friday','Kitchen 4','an oven inspection','bring an apron'),
('Train information','The station office','travel information session','Saturday','Platform 3','a timetable revision','check the departure board'),
('Music rehearsal','The orchestra manager','music rehearsal','Sunday','the rehearsal hall','a piano tuning appointment','bring the sheet music'),
('Tour booking','The visitor centre','walking tour','Monday','the clock tower','a guide change','wear comfortable shoes'),
('Photo exhibition','The photography club','photo review','Tuesday','the studio','a display repair','bring two prints'),
('Volunteer shift','The charity coordinator','volunteer induction','Wednesday','the donation centre','a shift adjustment','complete the registration form'),
('Sports event','The sports coordinator','team briefing','Thursday','the changing room','a field inspection','bring a water bottle'),
('Community bus','The travel office','bus route briefing','Friday','the ticket office','a stop relocation','collect the new timetable'),
('Order collection','The dispatch clerk','order collection','Saturday','Loading Bay 1','a forklift service','bring the order reference'),
('Printer training','The office assistant','printer training','Sunday','the copy room','a driver update','bring a sample document'),
('Staff meeting','The branch manager','staff meeting','Monday','the break room','a conference call conflict','read the agenda'),
('Equipment check','The maintenance supervisor','equipment inspection','Tuesday','Workshop 2','a sensor replacement','bring the checklist'),
('Hotel conference','The event planner','conference rehearsal','Wednesday','the ballroom','a sound system repair','test the presentation slides'),
('Stock delivery','The shop manager','stock delivery briefing','Thursday','the rear entrance','a delivery route change','check the packing list'),
('Payroll update','The payroll officer','payroll information session','Friday','the finance office','a tax form update','verify bank details'),
('Client visit','The account manager','client visit preparation','Saturday','the lounge','a visitor schedule change','print the visitor passes'),
('Quality review','The quality team','quality review','Sunday','the inspection room','a measurement tool calibration','bring the test results'),
]
GRAMMAR=[
('___ hour before the interview, she checked her notes.','An',['A','Some','Many'],'Hour begins with a vowel sound.'),
('He ___ the document yesterday.','signed',['has signed','signs','signing'],'Yesterday indicates a finished past time.'),
('The device ___ measures temperature is broken.','that',['who','where','whose'],'That introduces a defining clause describing the device.'),
('Employees must ___ their badges at the entrance.','show',['shows','showed','showing'],'A modal verb is followed by the base form.'),
('This method is ___ efficient than the previous one.','more',['most','much','many'],'More forms the comparative of efficient.'),
('The role involves planning, budgeting, and ___.','reporting',['report','reported','to report'],'Use parallel -ing forms.'),
('She avoided ___ during rush hour.','driving',['to drive','drive','drove'],'Avoid takes an -ing complement.'),
('The report contains several useful ___.','recommendations',['recommendation','recommend','recommends'],'Several requires a plural count noun.'),
('Please ___ a decision before noon.','make',['do','take up','perform'],'Make a decision is a standard collocation.'),
('Neither of the two rooms ___ available right now.','is',['are being','have been','were'],'Neither is treated as singular in formal agreement here; right now requires present time.'),
('The forms should ___ by the supervisor before submission.','be checked',['check','checked','be checking'],'A modal passive uses be plus past participle.'),
('The office is closed today ___ a power failure.','because of',['although','despite of','because'],'Because of introduces a noun phrase.'),
]
PROMPTS=[
('TOEFL','writing','Ask a professor for feedback on a draft and propose two meeting times.'),('TOEFL','speaking','Explain whether students should study in groups or alone, with an example.'),('TOEFL','writing','Reply to a classmate who asks how to prepare for a laboratory session.'),('TOEFL','speaking','Describe how you would organize a week with several deadlines.'),('TOEFL','writing','Contribute to a discussion about whether university libraries should extend their hours.'),('TOEFL','speaking','Explain one benefit and one limitation of online lectures.'),('TOEFL','writing','Write to a campus service about a problem with a room reservation.'),('TOEFL','speaking','Explain a skill you learned outside class and how you learned it.'),
('IELTS','writing','Discuss whether cities should prioritize public transport over private cars.'),('IELTS','speaking','Describe a memorable community event and explain why it mattered.'),('IELTS','writing','Write a letter to a neighbour about a recurring noise problem and propose a solution.'),('IELTS','speaking','Describe a useful object that you use regularly.'),('IELTS','writing','Discuss the advantages and disadvantages of flexible working hours.'),('IELTS','speaking','Explain how people in your area spend their free time.'),('IELTS','writing','Write a letter to a course provider asking about a weekend class.'),('IELTS','speaking','Describe a change that would improve your neighbourhood.'),
('TOEIC','writing','Reply to a client who asks whether a delivery can be moved to next week.'),('TOEIC','speaking','Explain how to welcome a new colleague on their first day.'),('TOEIC','writing','Inform staff about a temporary change to the office entrance.'),('TOEIC','speaking','Recommend a way to reduce delays in a team project.'),('TOEIC','writing','Request a revised invoice and identify the incorrect item.'),('TOEIC','speaking','Explain how you would prepare a workspace for a visitor.'),('TOEIC','writing','Respond to a customer asking about the availability of a training session.'),('TOEIC','speaking','Compare the benefits of email and face-to-face communication at work.'),
]
DAYS=['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']
def build():
 items=json.loads((DATA/'draft_items_v011.json').read_text()); rng=random.Random(20261206)
 # Retain IDs; remove ambiguous plural agreement distractor from baseline item.
 for x in items:
  if x['id']=='question-006':
   x['payload'].update(stem='The answer to each of the two questions ___ correct.',options=['are','have','is','be'],explanation='The subject answer is singular; the prepositional phrases do not change agreement.')
 def add(kind,skill,scope,payload):
  n=sum(x['kind']==kind for x in items)+1; id=f'{kind}-{n:03d}';items.append(dict(id=id,kind=kind,skill=skill,exam_scope=scope,payload=payload));return id
 def question(skill,scope,stem,answer,wrong,explanation,sid=None):
  options=[answer]+wrong;rng.shuffle(options);add('question',skill,scope,dict(stem=stem,options=options,answer_index=options.index(answer),explanation=explanation,stimulus_id=sid,authoring_method='original structured practice template',official_item=False))
 for skill,title,body,example in LESSONS:add('lesson',skill,'shared',dict(title=title,body=body,example=example,cefr=None))
 for kind,rows,skill in [('passage',READ,'reading'),('transcript',LISTEN,'listening')]:
  for i,(title,org,activity,day,place,reason,action) in enumerate(rows):
   scope=['TOEFL','IELTS','TOEIC'][i//9]
   if kind=='passage':text=f'{org} has announced the {activity} on {day}. Participants should meet at {place}. The venue was selected because of {reason}. Attendance is optional, but anyone planning to attend should {action}. The organizer will send any further changes directly to registered participants.'
   else:text=f'Hello, this is a message from {org.lower()}. Our {activity} will take place on {day}. Please meet us at {place}. We have made this arrangement because of {reason}. Before you come, please {action}. Thank you for listening.'
   sid=add(kind,skill,scope,dict(title=title,text=text,scenario='fictional original practice',**({'audio_path':None} if kind=='transcript' else {})))
   for field,stem,answer,explain,pool in [(3,'On which day is the activity scheduled?',day,'The stated day is '+day+'.',DAYS),(4,'Where should participants meet?',place,'The meeting location is '+place+'.',[r[4] for r in rows]),(5,'What explains the arrangement?',reason,'The stated reason is '+reason+'.',[r[5] for r in rows]),(6,'What should participants do beforehand?',action,'The instruction is to '+action+'.',[r[6] for r in rows]),(2,'Which activity is being announced?',activity,'The announcement concerns the '+activity+'.',[r[2] for r in rows])]:
    question(skill,scope,f'{title}: {stem}',answer,rng.sample(sorted(set(pool)-{answer}),3),explain,sid)
 for stem,answer,wrong,explanation in GRAMMAR:question('grammar','shared',stem,answer,wrong,explanation)
 for scope,skill,prompt in PROMPTS:add('prompt',skill,scope,dict(prompt=prompt,rubric=['Task completion','Coherence','Language accuracy','Appropriate vocabulary'],official_scoring=False))
 audio=DATA/'audio';audio.mkdir(exist_ok=True);exe=shutil.which('espeak')
 if not exe:raise RuntimeError('eSpeak required to regenerate audio; bundled WAVs already playable')
 for item in items:
  if item['kind']!='transcript':continue
  path=audio/(item['id']+'.wav');p=item['payload'];voice='en-us' if item['exam_scope']!='IELTS' else 'en-gb'
  subprocess.run([exe,'-v',voice,'-s','145','-w',str(path),'--stdin'],input=p['text'],text=True,check=True)
  p.update(audio_path=path.relative_to(ROOT).as_posix(),audio_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),audio_origin='synthetic eSpeak, original script',audio_voice=voice,media_review='pending')
 (DATA/'draft_items.json').write_text(json.dumps(items,indent=2,ensure_ascii=False),encoding='utf-8')
 print('Learning objects:',len(items))
if __name__=='__main__':build()
