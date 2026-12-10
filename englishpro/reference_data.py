"""Original bilingual quick-reference tables. Draft, not independently reviewed."""

def rows(text):
    return [line.strip().split('|') for line in text.strip().splitlines() if line.strip()]

TABLES=[]
def table(key,title,description,columns,data,answers):
    parsed=rows(data) if isinstance(data,str) else data
    assert all(len(r)==len(columns) and all(r) for r in parsed),key
    TABLES.append(dict(id=key,title=title,description=description,columns=columns,rows=parsed,answers=answers))

# Explicit inflections rather than automatically appending -ed (spelling matters).
VERB_COLUMNS=['V1 · Base','V2 · Past','V3 · Past participle','Arti Indonesia']
table('regular','Regular verbs · V1, V2, V3','V2 dan V3 umumnya sama: tambah -ed/-d, ubah konsonan + y menjadi -ied, atau gandakan konsonan bila diperlukan. V1 bukan selalu bentuk present untuk he/she/it.',VERB_COLUMNS,'''
accept|accepted|accepted|menerima
achieve|achieved|achieved|mencapai
add|added|added|menambahkan
agree|agreed|agreed|setuju
allow|allowed|allowed|mengizinkan
answer|answered|answered|menjawab
appear|appeared|appeared|muncul
apply|applied|applied|melamar; menerapkan
arrive|arrived|arrived|tiba
ask|asked|asked|bertanya; meminta
avoid|avoided|avoided|menghindari
believe|believed|believed|percaya
borrow|borrowed|borrowed|meminjam
call|called|called|menelepon
carry|carried|carried|membawa
change|changed|changed|mengubah
check|checked|checked|memeriksa
clean|cleaned|cleaned|membersihkan
close|closed|closed|menutup
collect|collected|collected|mengumpulkan
compare|compared|compared|membandingkan
complete|completed|completed|menyelesaikan
consider|considered|considered|mempertimbangkan
continue|continued|continued|melanjutkan
cook|cooked|cooked|memasak
copy|copied|copied|menyalin
create|created|created|menciptakan
cry|cried|cried|menangis
dance|danced|danced|menari
decide|decided|decided|memutuskan
deliver|delivered|delivered|mengantarkan
describe|described|described|mendeskripsikan
develop|developed|developed|mengembangkan
discuss|discussed|discussed|mendiskusikan
enjoy|enjoyed|enjoyed|menikmati
enter|entered|entered|memasuki
explain|explained|explained|menjelaskan
finish|finished|finished|menyelesaikan
follow|followed|followed|mengikuti
happen|happened|happened|terjadi
help|helped|helped|membantu
hope|hoped|hoped|berharap
identify|identified|identified|mengidentifikasi
imagine|imagined|imagined|membayangkan
improve|improved|improved|meningkatkan
include|included|included|menyertakan
invite|invited|invited|mengundang
join|joined|joined|bergabung
jump|jumped|jumped|melompat
learn|learned|learned|belajar (juga learnt)
like|liked|liked|menyukai
listen|listened|listened|mendengarkan
live|lived|lived|tinggal; hidup
look|looked|looked|melihat
love|loved|loved|mencintai
manage|managed|managed|mengelola; berhasil
move|moved|moved|bergerak; pindah
need|needed|needed|membutuhkan
notice|noticed|noticed|memperhatikan
open|opened|opened|membuka
order|ordered|ordered|memesan
organize|organized|organized|mengatur
paint|painted|painted|mengecat; melukis
pass|passed|passed|lulus; melewati
plan|planned|planned|merencanakan
play|played|played|bermain
prefer|preferred|preferred|lebih menyukai
prepare|prepared|prepared|mempersiapkan
promise|promised|promised|berjanji
provide|provided|provided|menyediakan
receive|received|received|menerima
remember|remembered|remembered|mengingat
repeat|repeated|repeated|mengulangi
reply|replied|replied|membalas
report|reported|reported|melaporkan
request|requested|requested|meminta
return|returned|returned|kembali; mengembalikan
save|saved|saved|menyimpan; menyelamatkan
share|shared|shared|berbagi
smile|smiled|smiled|tersenyum
start|started|started|memulai
stay|stayed|stayed|tinggal
stop|stopped|stopped|berhenti
study|studied|studied|belajar
suggest|suggested|suggested|menyarankan
support|supported|supported|mendukung
talk|talked|talked|berbicara
thank|thanked|thanked|berterima kasih
travel|traveled / travelled|traveled / travelled|bepergian
try|tried|tried|mencoba
turn|turned|turned|berbelok; memutar
use|used|used|menggunakan
visit|visited|visited|mengunjungi
wait|waited|waited|menunggu
walk|walked|walked|berjalan
want|wanted|wanted|menginginkan
wash|washed|washed|mencuci
watch|watched|watched|menonton
work|worked|worked|bekerja
worry|worried|worried|khawatir
''',[1,2,3])
table('irregular','Irregular verbs · V1, V2, V3','Hafalkan tiga bentuk, bukan hanya arti. Garis miring menunjukkan variasi yang diterima; beberapa bergantung dialek atau makna. Read V1 /riːd/, V2/V3 /red/.',VERB_COLUMNS,'''
arise|arose|arisen|muncul; timbul
awake|awoke|awoken|terbangun
be|was / were|been|adalah; berada; menjadi
bear|bore|borne / born|menanggung; melahirkan (born untuk kelahiran pasif)
beat|beat|beaten|mengalahkan; memukul
become|became|become|menjadi
begin|began|begun|memulai
bend|bent|bent|membengkokkan
bet|bet|bet|bertaruh
bite|bit|bitten|menggigit
bleed|bled|bled|berdarah
blow|blew|blown|meniup
break|broke|broken|memecahkan
bring|brought|brought|membawa
build|built|built|membangun
burn|burned / burnt|burned / burnt|membakar
burst|burst|burst|meledak
buy|bought|bought|membeli
catch|caught|caught|menangkap
choose|chose|chosen|memilih
come|came|come|datang
cost|cost|cost|berharga; membutuhkan biaya
cut|cut|cut|memotong
deal|dealt|dealt|menangani
dig|dug|dug|menggali
do|did|done|melakukan
draw|drew|drawn|menggambar; menarik
dream|dreamed / dreamt|dreamed / dreamt|bermimpi
drink|drank|drunk|minum
drive|drove|driven|mengemudi
eat|ate|eaten|makan
fall|fell|fallen|jatuh
feed|fed|fed|memberi makan
feel|felt|felt|merasakan
fight|fought|fought|bertarung
find|found|found|menemukan
fly|flew|flown|terbang
forget|forgot|forgotten|lupa
forgive|forgave|forgiven|memaafkan
freeze|froze|frozen|membeku
get|got|got / gotten|mendapatkan (gotten lazim di AS)
give|gave|given|memberikan
go|went|gone|pergi
grow|grew|grown|tumbuh
hang|hung|hung|menggantung (benda)
have|had|had|memiliki
hear|heard|heard|mendengar
hide|hid|hidden|bersembunyi; menyembunyikan
hit|hit|hit|memukul
hold|held|held|memegang
hurt|hurt|hurt|menyakiti
keep|kept|kept|menyimpan; menjaga
know|knew|known|mengetahui
lay|laid|laid|meletakkan
lead|led|led|memimpin
leave|left|left|meninggalkan; berangkat
lend|lent|lent|meminjamkan
let|let|let|membiarkan
lie|lay|lain|berbaring (bukan berbohong)
light|lit / lighted|lit / lighted|menyalakan
lose|lost|lost|kehilangan; kalah
make|made|made|membuat
mean|meant|meant|berarti
meet|met|met|bertemu
mistake|mistook|mistaken|salah mengira
pay|paid|paid|membayar
prove|proved|proved / proven|membuktikan
put|put|put|meletakkan
quit|quit|quit|berhenti
read|read|read|membaca
ride|rode|ridden|mengendarai
ring|rang|rung|berdering; menelepon
rise|rose|risen|naik; bangkit
run|ran|run|berlari
say|said|said|mengatakan
see|saw|seen|melihat
seek|sought|sought|mencari
sell|sold|sold|menjual
send|sent|sent|mengirim
set|set|set|menetapkan; meletakkan
shake|shook|shaken|mengguncang
shine|shone / shined|shone / shined|bersinar; mengilapkan
shoot|shot|shot|menembak; memotret
show|showed|shown / showed|menunjukkan
shut|shut|shut|menutup
sing|sang|sung|bernyanyi
sink|sank|sunk|tenggelam
sit|sat|sat|duduk
sleep|slept|slept|tidur
slide|slid|slid|meluncur
smell|smelled / smelt|smelled / smelt|mencium bau
speak|spoke|spoken|berbicara
spend|spent|spent|menghabiskan
spread|spread|spread|menyebarkan
stand|stood|stood|berdiri
steal|stole|stolen|mencuri
stick|stuck|stuck|menempel
strike|struck|struck / stricken|memukul; menyerang
swear|swore|sworn|bersumpah
sweep|swept|swept|menyapu
swim|swam|swum|berenang
take|took|taken|mengambil
teach|taught|taught|mengajar
tear|tore|torn|merobek
tell|told|told|memberi tahu
think|thought|thought|berpikir
throw|threw|thrown|melempar
understand|understood|understood|memahami
wake|woke|woken|bangun; membangunkan
wear|wore|worn|memakai
weep|wept|wept|menangis
win|won|won|menang
withdraw|withdrew|withdrawn|menarik kembali
write|wrote|written|menulis
''',[1,2,3])
table('verb_usage','Verb forms · cara penggunaan','V1 = base form, V2 = simple past, V3 = past participle. V3 biasanya membutuhkan auxiliary dalam perfect atau passive.', ['Bentuk / konteks','Pola','Contoh','Arti'],'''
V1 · simple present|I/you/we/they + V1|I write every day.|Saya menulis setiap hari.
V1 · modal|modal + V1|She can write well.|Dia bisa menulis dengan baik.
V1 · setelah did|did + V1|Did you write the letter?|Apakah kamu menulis surat itu?
V1 · infinitive|to + V1|I want to write.|Saya ingin menulis.
V2 · simple past|S + V2|I wrote yesterday.|Saya menulis kemarin.
V3 · present perfect|have/has + V3|I have written the letter.|Saya sudah menulis surat itu.
V3 · past perfect|had + V3|I had written it before lunch.|Saya sudah menulisnya sebelum makan siang.
V3 · passive voice|be + V3|The letter was written yesterday.|Surat itu ditulis kemarin.
V-s/es · present|he/she/it + V-s/es|She writes every day.|Dia menulis setiap hari.
V-ing · continuous|be + V-ing|I am writing now.|Saya sedang menulis sekarang.
V-ing · gerund|enjoy + V-ing|I enjoy writing.|Saya menikmati kegiatan menulis.
''',[1,2,3])
table('pronouns','Personal & possessive pronouns','Possessive determiner diikuti noun; possessive pronoun berdiri sendiri. Its sebagai possessive pronoun mandiri umumnya tidak digunakan.', ['Subject','Object','Poss. determiner','Poss. pronoun','Reflexive','Arti subjek'],'''
I|me|my|mine|myself|saya
You (singular)|you|your|yours|yourself|kamu
He|him|his|his|himself|dia (laki-laki)
She|her|her|hers|herself|dia (perempuan)
It|it|its|—|itself|itu (benda/hewan)
We|us|our|ours|ourselves|kami/kita
You (plural)|you|your|yours|yourselves|kalian
They|them|their|theirs|themselves|mereka
They (singular)|them|their|theirs|themselves / themself|dia (gender tidak diketahui/netral)
''',[1,2,3,4,5])
table('pronoun_examples','Pronouns · contoh penggunaan','Perhatikan posisi dan fungsi kata ganti dalam kalimat.', ['Jenis','Kata','Contoh','Arti'],'''
Subject|I|I love music.|Saya menyukai musik.
Object|me|She called me.|Dia menelepon saya.
Possessive determiner|my|This is my book.|Ini buku saya.
Possessive pronoun|mine|This book is mine.|Buku ini milik saya.
Reflexive|myself|I taught myself English.|Saya belajar bahasa Inggris secara mandiri.
Demonstrative|this / these|These are my notes.|Ini catatan saya.
Demonstrative|that / those|Those are yours.|Itu milikmu.
Interrogative|who|Who called you?|Siapa yang meneleponmu?
Interrogative|whose|Whose bag is this?|Tas siapa ini?
Relative|who|I know the person who called.|Saya mengenal orang yang menelepon.
Relative|which|This is the book which I bought.|Ini buku yang saya beli.
Indefinite|someone|Someone is at the door.|Ada seseorang di pintu.
Indefinite|everyone|Everyone is ready.|Semua orang siap.
Reciprocal|each other|We help each other.|Kami saling membantu.
''',[2,3])
table('nouns','Nouns · singular & plural','Countable noun dapat dihitung; uncountable noun biasanya tidak memakai a/an atau bentuk plural dalam makna tersebut.', ['Singular / base','Plural','Jenis','Arti'],'''
book|books|countable|buku
student|students|countable|pelajar
teacher|teachers|countable|guru
friend|friends|countable|teman
class|classes|countable|kelas
box|boxes|countable|kotak
bus|buses|countable|bus
watch|watches|countable|jam tangan
city|cities|countable|kota
baby|babies|countable|bayi
country|countries|countable|negara
family|families|countable|keluarga
key|keys|countable|kunci
boy|boys|countable|anak laki-laki
leaf|leaves|countable|daun
knife|knives|countable|pisau
roof|roofs|countable|atap
potato|potatoes|countable|kentang
photo|photos|countable|foto
child|children|irregular plural|anak
person|people|irregular plural|orang
man|men|irregular plural|laki-laki
woman|women|irregular plural|perempuan
foot|feet|irregular plural|kaki
tooth|teeth|irregular plural|gigi
mouse|mice|irregular plural|tikus
goose|geese|irregular plural|angsa
sheep|sheep|same form|domba
deer|deer|same form|rusa
fish|fish / fishes|same form / species|ikan
analysis|analyses|irregular plural|analisis
criterion|criteria|irregular plural|kriteria
phenomenon|phenomena|irregular plural|fenomena
water|—|uncountable|air
rice|—|uncountable|beras; nasi
information|—|uncountable|informasi
advice|—|uncountable|nasihat
furniture|—|uncountable|perabotan
equipment|—|uncountable|peralatan
homework|—|uncountable|pekerjaan rumah
research|—|uncountable (umum)|penelitian
news|—|uncountable|berita
money|—|uncountable (umum)|uang
luggage|—|uncountable|barang bawaan
''',[1,2,3])
table('personal','Personal phrases · perkenalan dan kehidupan pribadi','Frasa siap pakai untuk memperkenalkan diri, berbicara tentang rutinitas, pendapat, kebutuhan dan rencana. Ganti bagian yang sesuai dengan dirimu.', ['Situasi','Frasa / kalimat','Arti'],'''
Nama|My name is Rani.|Nama saya Rani.
Asal|I am from Indonesia.|Saya berasal dari Indonesia.
Domisili|I live in Semarang.|Saya tinggal di Semarang.
Umur|I am twenty years old.|Saya berusia dua puluh tahun.
Status|I am a university student.|Saya seorang mahasiswa.
Jurusan|I major in computer science.|Saya mengambil jurusan ilmu komputer.
Pekerjaan|I work as a designer.|Saya bekerja sebagai desainer.
Hobi|I enjoy reading books.|Saya suka membaca buku.
Minat|I am interested in technology.|Saya tertarik pada teknologi.
Keluarga|I have two siblings.|Saya memiliki dua saudara kandung.
Rutinitas|I usually wake up at six.|Saya biasanya bangun pukul enam.
Kebiasaan|I study English every day.|Saya belajar bahasa Inggris setiap hari.
Kesukaan|I prefer tea to coffee.|Saya lebih suka teh daripada kopi.
Ketidaksukaan|I am not a fan of crowds.|Saya kurang menyukai keramaian.
Perasaan|I feel a little nervous.|Saya merasa sedikit gugup.
Kemampuan|I can speak a little English.|Saya bisa berbicara sedikit bahasa Inggris.
Kekuatan|I am good at solving problems.|Saya pandai memecahkan masalah.
Kelemahan|I struggle with pronunciation.|Saya kesulitan dalam pelafalan.
Pengalaman|I have studied English for two years.|Saya sudah belajar bahasa Inggris selama dua tahun.
Pengalaman|I have never been abroad.|Saya belum pernah ke luar negeri.
Tujuan|I want to improve my English.|Saya ingin meningkatkan bahasa Inggris saya.
Rencana|I am going to apply for a scholarship.|Saya berencana melamar beasiswa.
Harapan|I hope to study abroad.|Saya berharap dapat belajar di luar negeri.
Pendapat|In my opinion, practice is important.|Menurut saya, latihan itu penting.
Persetujuan|I agree with you.|Saya setuju denganmu.
Ketidaksetujuan|I see your point, but I disagree.|Saya memahami maksudmu, tetapi saya tidak setuju.
Permintaan|Could you help me, please?|Bisakah kamu membantu saya?
Klarifikasi|Could you say that again?|Bisakah kamu mengulanginya?
Ketidakpahaman|I do not quite understand.|Saya belum begitu memahami.
Izin|May I ask a question?|Bolehkah saya bertanya?
Maaf|I am sorry for being late.|Saya minta maaf karena terlambat.
Terima kasih|I appreciate your help.|Saya menghargai bantuanmu.
Penutup|It was nice talking to you.|Senang berbicara denganmu.
''',[1,2])
table('adjectives','Adjectives · comparative & superlative','Gunakan -er/-est pada banyak adjective pendek, more/most pada adjective panjang, dan hafalkan pengecualian.', ['Adjective','Comparative','Superlative','Arti'],'''
big|bigger|biggest|besar
small|smaller|smallest|kecil
tall|taller|tallest|tinggi
short|shorter|shortest|pendek
fast|faster|fastest|cepat
slow|slower|slowest|lambat
hot|hotter|hottest|panas
cold|colder|coldest|dingin
happy|happier|happiest|bahagia
easy|easier|easiest|mudah
busy|busier|busiest|sibuk
heavy|heavier|heaviest|berat
beautiful|more beautiful|most beautiful|indah
interesting|more interesting|most interesting|menarik
difficult|more difficult|most difficult|sulit
important|more important|most important|penting
expensive|more expensive|most expensive|mahal
useful|more useful|most useful|berguna
good|better|best|baik
bad|worse|worst|buruk
far|farther / further|farthest / furthest|jauh
''',[1,2,3])
table('adverbs','Adverbs · keterangan','Adverb dapat menerangkan verb, adjective, adverb lain, atau seluruh klausa. Posisi bergantung jenisnya.', ['Adverb','Jenis','Contoh','Arti'],'''
always|frequency|I always study at night.|selalu
usually|frequency|She usually walks to school.|biasanya
often|frequency|We often cook together.|sering
sometimes|frequency|I sometimes forget.|kadang-kadang
rarely|frequency|He rarely eats out.|jarang
never|frequency|They never arrive late.|tidak pernah
quickly|manner|She answered quickly.|dengan cepat
carefully|manner|Read the instructions carefully.|dengan hati-hati
well|manner|He speaks English well.|dengan baik
hard|manner|They work hard.|dengan giat
hardly|degree|I hardly know him.|hampir tidak
very|degree|It is very cold.|sangat
quite|degree|It is quite easy.|cukup (bergantung konteks)
too|degree|The bag is too heavy.|terlalu
almost|degree|I almost finished.|hampir
already|time|I have already eaten.|sudah
yet|time|Have you finished yet?|sudah (pertanyaan)
still|time|She is still waiting.|masih
soon|time|See you soon.|segera
here|place|Please sit here.|di sini
there|place|Put the bag there.|di sana
''',[1,2,3])
table('prepositions','Prepositions · waktu, tempat, arah','At biasanya titik waktu/tempat, on hari/permukaan, in periode atau ruang. Pelajari juga pasangan tetap.', ['Preposition','Fungsi','Contoh','Arti'],'''
at|waktu|at seven o’clock|pukul tujuh
on|waktu|on Monday|pada hari Senin
in|waktu|in December|pada bulan Desember
at|tempat|at the station|di stasiun
on|tempat|on the table|di atas meja
in|tempat|in the room|di dalam ruangan
under|tempat|under the chair|di bawah kursi
above|tempat|above the door|di atas pintu
between|tempat|between two buildings|di antara dua bangunan
among|tempat|among friends|di antara teman-teman
beside|tempat|beside the window|di samping jendela
behind|tempat|behind the house|di belakang rumah
in front of|tempat|in front of the school|di depan sekolah
next to|tempat|next to the bank|di sebelah bank
near|tempat|near the market|dekat pasar
to|arah|go to school|pergi ke sekolah
from|asal|come from Indonesia|berasal dari Indonesia
into|arah|walk into the room|berjalan masuk ke ruangan
through|arah|walk through the park|berjalan melewati taman
across|arah|walk across the street|menyeberangi jalan
for|durasi|for two hours|selama dua jam
since|titik awal|since Monday|sejak Senin
until|batas waktu|until Friday|sampai Jumat
by|tenggat|by Friday|paling lambat Jumat
with|penyerta|with my family|bersama keluarga saya
without|ketiadaan|without sugar|tanpa gula
about|topik|talk about music|berbicara tentang musik
''',[1,2,3])
table('conjunctions','Conjunctions & connectors','Conjunction menghubungkan unsur atau klausa; sentence connector seperti however tidak menyambung dua independent clauses hanya dengan koma.', ['Kata','Fungsi','Contoh','Arti'],'''
and|addition|I read and write.|dan
but|contrast|I tried, but I failed.|tetapi
or|choice|Would you like tea or coffee?|atau
so|result|I was tired, so I slept.|jadi
because|reason|I stayed home because it rained.|karena
although|contrast|Although it rained, we went out.|meskipun
if|condition|Call me if you need help.|jika
unless|condition|I will go unless it rains.|kecuali jika
when|time|Call me when you arrive.|ketika
while|time|I cooked while she studied.|sementara
before|time|Wash your hands before you eat.|sebelum
after|time|We left after the meeting ended.|setelah
however|contrast|It was hard. However, I passed.|namun
therefore|result|It rained. Therefore, we stayed home.|oleh karena itu
moreover|addition|It is cheap. Moreover, it is useful.|selain itu
for example|illustration|Try a hobby; for example, try painting.|misalnya
in contrast|contrast|I like tea. In contrast, he likes coffee.|sebaliknya
''',[1,2,3])
table('determiners','Articles & quantifiers','Pilih article berdasarkan bunyi dan konteks, serta quantifier berdasarkan countable/uncountable.', ['Kata','Penggunaan','Contoh','Arti / fungsi'],'''
a|singular countable, bunyi konsonan|a university|sebuah universitas
an|singular countable, bunyi vokal|an hour|satu jam
the|referen tertentu|the book on my desk|buku yang ada di meja saya
zero article|plural/uncountable umum|Water is essential.|air secara umum
some|plural/uncountable|some books; some water|beberapa; sejumlah
any|pertanyaan/negatif umum|Do you have any questions?|ada pertanyaan?
many|plural countable|many students|banyak mahasiswa
much|uncountable|much time|banyak waktu
a lot of|keduanya|a lot of work|banyak pekerjaan
few|plural countable, hampir tidak ada|few opportunities|sedikit kesempatan (negatif)
a few|plural countable, ada beberapa|a few friends|beberapa teman
little|uncountable, hampir tidak ada|little time|hampir tidak ada waktu
a little|uncountable, ada sedikit|a little money|sedikit uang
each|singular countable|each student|setiap mahasiswa (satu per satu)
every|singular countable|every day|setiap hari
both|dua unsur|both answers|kedua jawaban
either|salah satu dari dua|either option|salah satu pilihan
neither|tidak satu pun dari dua|neither answer|tidak satu pun jawaban
''',[1,2,3])
table('tenses','12 tense patterns · ringkasan','S = subject. Bentuk future di sini menggunakan will; bahasa Inggris juga menyatakan masa depan dengan going to dan bentuk present. Pola ini adalah ringkasan afirmatif.', ['Tense','Pola','Contoh','Arti'],'''
Simple present|S + V1(s/es)|She studies every day.|Dia belajar setiap hari.
Present continuous|S + am/is/are + V-ing|She is studying now.|Dia sedang belajar sekarang.
Present perfect|S + have/has + V3|She has studied the topic.|Dia sudah mempelajari topik itu.
Present perfect continuous|S + have/has been + V-ing|She has been studying for two hours.|Dia sudah belajar selama dua jam (aktivitas berlanjut/baru selesai).
Simple past|S + V2|She studied yesterday.|Dia belajar kemarin.
Past continuous|S + was/were + V-ing|She was studying at eight.|Dia sedang belajar pada pukul delapan saat itu.
Past perfect|S + had + V3|She had studied before the test.|Dia sudah belajar sebelum ujian saat itu.
Past perfect continuous|S + had been + V-ing|She had been studying for two hours before lunch.|Dia telah belajar selama dua jam sebelum makan siang saat itu.
Simple future|S + will + V1|She will study tomorrow.|Dia akan belajar besok.
Future continuous|S + will be + V-ing|She will be studying at eight tomorrow.|Dia akan sedang belajar pukul delapan besok.
Future perfect|S + will have + V3|She will have finished by Friday.|Dia akan sudah selesai paling lambat Jumat.
Future perfect continuous|S + will have been + V-ing|She will have been studying for two hours by noon.|Menjelang tengah hari durasi belajarnya akan mencapai dua jam.
''',[1,2,3])
table('auxiliaries','To be, auxiliaries & modals','Be, do, have berubah sesuai subjek dan tense. Modal seperti can dan must diikuti V1 tanpa to.', ['Bentuk','Fungsi','Contoh','Arti'],'''
am|be · I|I am ready.|Saya siap.
is|be · he/she/it|She is ready.|Dia siap.
are|be · you/we/they|They are ready.|Mereka siap.
was|past be · I/he/she/it|I was tired.|Saya lelah saat itu.
were|past be · you/we/they|We were late.|Kami terlambat saat itu.
do|present auxiliary|Do you know him?|Apakah kamu mengenalnya?
does|present auxiliary|Does she work here?|Apakah dia bekerja di sini?
did|past auxiliary|Did you call?|Apakah kamu menelepon?
have|perfect auxiliary|I have finished.|Saya sudah selesai.
has|perfect auxiliary|She has arrived.|Dia sudah tiba.
had|past perfect auxiliary|They had left before noon.|Mereka sudah pergi sebelum tengah hari saat itu.
can|ability|I can swim.|Saya bisa berenang.
could|polite request|Could you help me?|Bisakah kamu membantu saya?
may|permission / possibility|May I come in?|Bolehkah saya masuk?
might|possibility|It might rain.|Mungkin akan hujan.
must|strong obligation|You must wear a helmet.|Kamu harus memakai helm.
should|advice|You should rest.|Sebaiknya kamu beristirahat.
will|future / willingness|I will help you.|Saya akan membantumu.
would|polite preference|I would like some tea.|Saya ingin teh.
''',[1,2,3])
table('questions','Question words & sentence patterns','Gunakan auxiliary sesuai tense. Pertanyaan subject seperti Who called? tidak membutuhkan do-support.', ['Pola / kata','Contoh','Arti'],'''
What|What do you do?|Apa pekerjaanmu?
Who|Who called you?|Siapa yang meneleponmu?
Whom (formal)|Whom did you invite?|Siapa yang kamu undang?
Whose|Whose phone is this?|Ponsel siapa ini?
Which|Which one do you prefer?|Mana yang lebih kamu sukai?
Where|Where do you live?|Di mana kamu tinggal?
When|When did you arrive?|Kapan kamu tiba?
Why|Why are you late?|Mengapa kamu terlambat?
How|How are you?|Bagaimana kabarmu?
How much|How much does it cost?|Berapa harganya?
How many|How many books do you have?|Berapa banyak buku yang kamu miliki?
How often|How often do you exercise?|Seberapa sering kamu berolahraga?
How long|How long have you lived here?|Sudah berapa lama kamu tinggal di sini?
S + V + O|I read books.|Saya membaca buku.
S + be + adjective|I am happy.|Saya bahagia.
S + do/does not + V1|She does not work here.|Dia tidak bekerja di sini.
S + did not + V1|I did not go yesterday.|Saya tidak pergi kemarin.
Be + S + adjective?|Are you ready?|Apakah kamu siap?
Modal + S + V1?|Can you swim?|Apakah kamu bisa berenang?
''',[1,2])
table('phrasal','Phrasal verbs · sehari-hari','Makna phrasal verb sering berbeda dari verb dasarnya. Pelajari frasa dalam konteks.', ['Phrasal verb','Arti','Contoh'],'''
wake up|bangun tidur|I wake up at six.
get up|bangkit dari tempat tidur|I get up early.
turn on|menyalakan|Turn on the light.
turn off|mematikan|Turn off the TV.
look for|mencari|I am looking for my keys.
look after|menjaga|She looks after her brother.
look up|mencari informasi|Look up the word in a dictionary.
find out|mengetahui|I found out the truth.
figure out|memahami; menemukan solusi|I figured out the answer.
give up|menyerah|Do not give up.
pick up|menjemput; mengambil|I will pick you up at six.
put off|menunda|We put off the meeting.
put on|mengenakan|Put on your jacket.
take off|melepas; lepas landas|Take off your shoes.
run out of|kehabisan|We ran out of milk.
get along with|berhubungan baik dengan|I get along with my classmates.
carry on|melanjutkan|Please carry on.
come back|kembali|Come back soon.
check in|melapor kedatangan|We checked in at the hotel.
check out|keluar dari hotel; melihat|We checked out at noon.
fill in|mengisi (formulir)|Fill in the form.
hand in|menyerahkan|Hand in your assignment.
set up|menyiapkan|We set up a new account.
work out|berolahraga; berhasil|I work out every morning.
show up|datang; muncul|He showed up late.
''',[1,2])
table('collocations','Collocations · pasangan kata','Hafalkan pasangan alami dalam bahasa Inggris, bukan terjemahan kata per kata.', ['Collocation','Arti','Contoh'],'''
make a decision|membuat keputusan|We need to make a decision.
make a mistake|membuat kesalahan|I made a mistake.
make progress|membuat kemajuan|She is making progress.
make an effort|berusaha|Make an effort to listen.
do homework|mengerjakan PR|I do my homework at night.
do research|melakukan penelitian|They do research on education.
do your best|melakukan yang terbaik|Just do your best.
take a break|beristirahat sejenak|Let us take a break.
take notes|mencatat|Take notes during class.
take responsibility|bertanggung jawab|He took responsibility for the error.
have a conversation|berbincang|We had a conversation.
have breakfast|sarapan|I have breakfast at seven.
pay attention|memperhatikan|Pay attention to the instructions.
catch a bus|naik bus|I caught a bus to school.
meet a deadline|memenuhi tenggat|We must meet the deadline.
heavy rain|hujan deras|Heavy rain delayed the flight.
strong coffee|kopi pekat|I like strong coffee.
express an opinion|mengungkapkan pendapat|She expressed her opinion.
reach a conclusion|mencapai kesimpulan|We reached a conclusion.
provide evidence|memberikan bukti|The report provides evidence.
''',[1,2])
table('word_families','Word families · noun, verb, adjective, adverb','Bentuk dalam satu keluarga kata tidak selalu memiliki makna yang identik. Gunakan bentuk sesuai posisi dan konteks.', ['Noun','Verb','Adjective','Adverb','Arti inti'],'''
beauty|beautify|beautiful|beautifully|keindahan
success|succeed|successful|successfully|keberhasilan
creation|create|creative|creatively|penciptaan
education|educate|educational|educationally|pendidikan
decision|decide|decisive|decisively|keputusan
communication|communicate|communicative|communicatively|komunikasi
information|inform|informative|informatively|informasi
improvement|improve|improved|—|peningkatan
development|develop|developed|—|pengembangan
strength|strengthen|strong|strongly|kekuatan
confidence|—|confident|confidently|kepercayaan diri
accuracy|—|accurate|accurately|ketepatan
analysis|analyze|analytical|analytically|analisis
application|apply|applicable|—|penerapan; permohonan
competition|compete|competitive|competitively|persaingan
comparison|compare|comparative|comparatively|perbandingan
importance|—|important|importantly|kepentingan
performance|perform|performing|—|kinerja
explanation|explain|explanatory|—|penjelasan
preparation|prepare|prepared|—|persiapan
''',[1,2,3,4])
table('academic','Academic & scholarship phrases','Frasa untuk writing, speaking, akademik, dan wawancara beasiswa. Sesuaikan klaim dengan bukti; jangan menghafal esai utuh.', ['Fungsi','Frasa','Arti'],'''
Pendapat|From my perspective, ...|Dari sudut pandang saya, ...
Argumen|One possible explanation is that ...|Salah satu kemungkinan penjelasannya adalah ...
Bukti|The evidence suggests that ...|Bukti menunjukkan bahwa ...
Contoh|A clear example of this is ...|Contoh jelas dari hal ini adalah ...
Perbandingan|Compared with ..., ...|Dibandingkan dengan ..., ...
Kontras|On the other hand, ...|Di sisi lain, ...
Konsesi|Although this is true, ...|Meskipun hal ini benar, ...
Sebab|This may be due to ...|Hal ini mungkin disebabkan oleh ...
Hasil|As a result, ...|Akibatnya, ...
Kehati-hatian|It is likely that ...|Kemungkinan besar ...
Keterbatasan|One limitation of this approach is ...|Salah satu keterbatasan pendekatan ini adalah ...
Kesimpulan|Overall, the findings indicate that ...|Secara keseluruhan, temuan menunjukkan bahwa ...
Motivasi|I am applying for this scholarship because ...|Saya melamar beasiswa ini karena ...
Target|My long-term goal is to ...|Tujuan jangka panjang saya adalah ...
Kontribusi|I hope to contribute to ...|Saya berharap dapat berkontribusi pada ...
Pengalaman|This experience taught me how to ...|Pengalaman ini mengajari saya cara ...
Pengembangan|I would like to develop my skills in ...|Saya ingin mengembangkan keterampilan saya dalam ...
''',[1,2])
