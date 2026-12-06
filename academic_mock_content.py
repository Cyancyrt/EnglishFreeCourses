"""Short original academic reading passages; synthetic studies, not reports of real research."""
# Topic, method, finding, limitation, follow-up (all fictional classroom investigations).
STUDIES=[
('Urban tree shade','recorded temperatures beneath trees and at exposed benches at noon','the shaded benches were cooler on the observation days','the observations covered only one season','repeat the measurements during winter'),
('Seed germination','placed equal numbers of bean seeds on moist paper at three temperatures','seeds at the middle temperature germinated most quickly','the experiment used only one seed variety','test several varieties under the same conditions'),
('Museum labels','compared how long visitors spent beside objects with short and long labels','short labels attracted more initial attention','the study did not measure what visitors remembered','ask visitors to recall key facts after their visit'),
('River sediment','collected water samples upstream and downstream of a construction site','the downstream samples contained more suspended particles','samples were taken after a single storm','collect samples on dry days as well'),
('Bird feeders','placed identical feeders at different distances from a busy path','feeders farther from the path received more visits','the researchers did not identify every visiting species','record species with a camera during future observations'),
('Building insulation','compared the cooling rates of two identical boxes with different wall materials','the insulated box lost heat more slowly','neither box represented a full-sized building','repeat the comparison using larger test structures'),
('Reading breaks','asked two groups to read the same article with or without a brief pause','the group with a pause answered more detail questions correctly','participants read only one type of article','compare results across several genres'),
('Wetland restoration','counted aquatic plants in restored and unrestored plots','the restored plots contained more plant species','the plots differed in their previous land use','compare plots with similar land-use histories'),
('Clay pottery','heated replicas of clay vessels at different temperatures','vessels fired at the higher temperature absorbed less water','the clay came from a single source','test clay from several deposits'),
('Solar panel angle','measured electrical output from small panels set at three angles','the middle angle produced the most electricity during the trial','the trial took place on one clear afternoon','measure output across different weather conditions'),
('Soil compaction','measured how rapidly water entered soil with different compaction levels','water entered loosely packed soil more rapidly','the same soil type was used throughout','repeat the trial using sandy and clay-rich soils'),
('Coral models','compared water movement around differently shaped artificial coral structures','more complex shapes slowed local water movement','the models did not include living organisms','observe flow around living coral in a controlled setting'),
('Acoustic panels','played the same recorded sound in rooms with and without panels','the room with panels had a shorter echo','the rooms were tested at only one sound level','repeat the comparison at different frequencies'),
('Paper recycling','compared sheets made with different proportions of recycled fibres','the mixture with fewer recycled fibres resisted tearing more strongly','the sheets were produced with one drying technique','compare alternative drying methods'),
('Night lighting','counted insects near lamps that emitted different colours of light','the blue-rich lamps attracted more insects during the trial','the observations were confined to one location','compare lamps in several habitats'),
('Map design','asked volunteers to find the same destinations using two map layouts','the simplified map led to faster route choices','volunteers were all familiar with the local area','repeat the task with first-time visitors'),
]
def refine(items):
    from collections import defaultdict
    import random
    rng=random.Random(714)
    by={i['id']:i for i in items};groups=defaultdict(list)
    for i in items:
        p=i['payload']
        if p.get('unit') in ('itp_reading','ibt_academic','ac_mcq') and p.get('stimulus_id'):groups[p['stimulus_id']].append(i)
        if p.get('unit')=='itp_error':p['explanation']='The singular subject requires has been checked, not have/were been checked.'
    assert len(groups)==16
    for j,(sid,qs) in enumerate(groups.items()):
        topic,method,result,limit,nextstep=STUDIES[j];other=[STUDIES[(j+k)%len(STUDIES)] for k in (1,2,3)]
        by[sid]['payload'].update(title=topic,text=f'{topic}\n\nIn a hypothetical classroom investigation, researchers {method}. They kept the remaining procedures constant where possible. Their results showed that {result}. The investigators cautioned that {limit}. They treated the finding as preliminary rather than as a universal conclusion. To examine whether the result applies more broadly, they proposed to {nextstep}.')
        rows=[(f'What method did the investigators use in the {topic.lower()} study?',method,[x[1] for x in other],f'The first paragraph describes how they {method}.'),(f'What did the investigators find about {topic.lower()}?',result,[x[2] for x in other],f'The reported finding is that {result}.'),(f'Which limitation is acknowledged in the {topic.lower()} study?',limit,[x[3] for x in other],f'The researchers explicitly note that {limit}.'),(f'What follow-up is proposed for the {topic.lower()} study?',nextstep,[x[4] for x in other],f'The investigators propose to {nextstep}.'),(f'What can reasonably be inferred about the {topic.lower()} finding?','It provides preliminary evidence under the conditions tested.',['It proves the same outcome in every possible setting.','It establishes that no further observations are necessary.','It contradicts every previous investigation.'],'The authors describe the finding as preliminary and propose further research.')]
        for q,(stem,key,wrong,why) in zip(qs,rows):
            opts=[key,*wrong];rng.shuffle(opts);q['payload'].update(title=stem[:150],stem=stem,options=opts,key=opts.index(key),explanation=why)
    for j,i in enumerate([i for i in items if i['payload'].get('unit')=='ac_short']):
        topic,method,result,limit,nextstep=STUDIES[j+8];sid=i['payload']['stimulus_id'];p=by[sid]['payload'];p.update(title=topic+' — research note',text=f'Topic: {topic}. The researchers {method}. They observed that {result}. A limitation was that {limit}.')
        # exact topic name is the requested phrase; contextual short-answer practice, not official word-limit tasks
        i['payload'].update(title='Identify the research topic',stem='Which research topic is named in the note? Write its title (up to three words).',key=[topic],explanation=f'The note identifies the topic as {topic}.')
