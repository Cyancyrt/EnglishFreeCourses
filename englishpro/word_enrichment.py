"""Selected original learner supplements, attached to precise sense definitions.
No inferred word family or antonym from spelling alone.
"""
FAMILIES=[['analyze','analysis','analytical','analyst','analytically'],['beauty','beautiful','beautifully','beautify'],['develop','development','developer','developed','developing'],['educate','education','educational','educator'],['decide','decision','decisive','indecisive'],['inform','information','informative','informed'],['communicate','communication','communicative','communicator'],['employ','employment','employee','employer','unemployment'],['create','creation','creative','creativity','creator'],['evaluate','evaluation','evaluative'],['assess','assessment','assessor'],['predict','prediction','predictable','unpredictable'],['agree','agreement','disagree','disagreement'],['improve','improvement'],['compare','comparison','comparative'],['describe','description','descriptive'],['explain','explanation','explanatory'],['organize','organization','organizer','organizational'],['succeed','success','successful','successfully'],['apply','application','applicant','applicable'],['research','researcher'],['interpret','interpretation','interpreter'],['produce','product','production','producer','productive','productivity'],['reduce','reduction'],['respond','response','responsive'],['depend','dependent','dependence','independent','independence'],['vary','variation','variety','variable','various'],['accept','acceptance','acceptable','unacceptable'],['achieve','achievement','achievable'],['effective','effectively','effectiveness','ineffective']]
# (word, exact learner meaning prefix, synonyms, antonyms, additional collocations)
SUPPLEMENTS=[
('analysis','analisis',['examination','study'],[],['detailed analysis','statistical analysis']),
('analyze','menganalisis',['examine','study'],[],['analyze the results','analyze a problem']),
('bank','bank',['financial institution'],[],['bank account','bank loan']),
('bank','tepi',['riverbank'],[],['river bank','along the bank']),
('charge','menagih',['bill'],[],['charge a fee','charge for a service']),
('charge','mengisi',['recharge'],[],['charge a battery','fully charge']),
('charge','biaya',['fee'],[],['service charge','additional charge']),
('beautiful','indah',['lovely','attractive'],['ugly'],['beautiful scenery','beautiful smile']),
('increase','meningkat',['rise','grow'],['decrease'],['increase gradually','increase by ten percent']),
('decrease','menurun',['decline','fall'],['increase'],['decrease sharply','decrease in demand']),
('accept','menerima',['agree to'],['reject'],['accept an offer','accept responsibility']),
('reject','menolak',['turn down'],['accept'],['reject a proposal','reject an offer']),
('agree','setuju',['concur'],['disagree'],['agree with someone','agree on a plan']),
('close','menutup',['shut'],['open'],['close a window','close the gate']),
('close','dekat',['near'],['distant'],['close to home','close to the station']),
('assess','menilai',['evaluate'],[],['assess the risk','assess progress']),
('evaluate','mengevaluasi',['assess'],[],['evaluate evidence','evaluate performance']),
('predict','memprediksi',['forecast'],[],['predict demand','predict the result']),
('book','memesan',['reserve'],[],['book a flight','book a ticket']),
('book','buku',['volume'],[],['read a book','write a book']),
]
def enrichment(word):
    family=next(([v for v in group if v!=word] for group in FAMILIES if word in group),[])
    return {'word_family':family,'usage':[{'meaning_prefix':m,'synonyms':s,'antonyms':a,'collocations':c} for w,m,s,a,c in SUPPLEMENTS if w==word]}
