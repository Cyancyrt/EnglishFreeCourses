"""Concise contextual mini-dictionary, original Indonesian definitions.
Only lesson text is searched; quiz answers and keys are never inspected.
"""
import re
from functools import lru_cache

# Canonical display | short Indonesian explanation | alternative spellings/terms
_DATA = '''
Predikat finit|Predikat yang mengandung verba finit, yaitu verba penanda waktu atau modalitas klausa.|finite predicate
Verba finit|Verba yang menandai tense, kesesuaian subjek, atau modalitas dalam klausa.|finite verb;finite verbs;finiteness;verba finit
Verba nonfinit|Verba yang tidak menandai tense secara mandiri, misalnya to go atau going.|non-finite;nonfinite;non finit;non-finit
Klausa|Kelompok kata dengan predikat; biasanya memiliki subjek.|clause;clauses;klausa
Frasa|Kelompok kata yang berfungsi sebagai satu unsur dalam kalimat.|phrase;phrases;frasa
Subjek|Unsur yang menjadi pokok klausa dan biasanya menentukan kesesuaian verba.|subject;subjek
Predikat|Bagian klausa yang menyatakan tindakan atau keadaan subjek.|predicate;predikat
Komplemen|Unsur yang diperlukan atau dipilih untuk melengkapi makna suatu konstruksi.|complement;complements;komplemen
Adjunct|Unsur tambahan seperti keterangan waktu atau tempat yang tidak wajib.|adjunct;adjuncts
Objek|Unsur yang menerima atau menjadi sasaran hubungan suatu verba.|object;objek
Head|Kata inti yang menentukan jenis sebuah frasa.|head
Modifier|Unsur yang memperjelas atau membatasi kata atau frasa lain.|modifier;modifiers;modifikasi;memodifikasi
Sintaksis|Aturan susunan kata dan hubungan antarunsur kalimat.|syntax;sintaksis
Morfologi|Kajian bentuk kata dan bagian-bagian pembentuknya.|morphology;morfologi
Morfem|Bagian terkecil kata yang memiliki makna atau fungsi grammar.|morpheme;morfem
Lexeme|Satuan kosakata dasar yang mencakup bentuk seperti work, works, worked.|lexeme
Kelas kata|Kategori kata berdasarkan perilakunya, misalnya noun atau verb.|word class;word classes;part of speech;parts of speech;kelas kata
Fungsi gramatikal|Peran suatu unsur dalam kalimat, misalnya subjek, objek, atau komplemen.|grammatical function;grammatical functions;fungsi gramatikal
Nomina (noun)|Kata yang menyebut orang, benda, tempat, atau konsep.|noun;nouns;nomina
Verba (verb)|Kata yang menyatakan tindakan, kejadian, atau keadaan.|verb;verbs;verba;kata kerja
Adjective|Kata sifat yang menerangkan nomina atau memberi sifat pada subjek.|adjective;adjectives;adjektiva;kata sifat
Adverb|Kata yang menerangkan verba, sifat, adverb lain, atau klausa.|adverb;adverbs;adverbia
Determiner|Kata di depan nomina yang menunjukkan rujukan atau jumlah, misalnya the, my, some.|determiner;determiners
Pronoun|Kata ganti yang dapat merujuk orang, benda, atau unsur lain.|pronoun;pronouns;pronomina;kata ganti
Preposition|Kata depan yang menunjukkan hubungan, misalnya waktu, tempat, atau arah.|preposition;prepositions;preposisi;kata depan
Conjunction|Kata penghubung unsur atau klausa, seperti and, but, because.|conjunction;conjunctions;konjungsi
Interjection|Kata seru untuk reaksi, misalnya oh atau ouch.|interjection;interjections
Noun phrase|Frasa yang intinya nomina atau kata ganti.|noun phrase;noun phrases;frasa nomina
Verb phrase|Frasa dengan verba sebagai inti, termasuk auxiliary jika ada.|verb phrase;verb phrases;frasa verba
Adjective phrase|Frasa dengan adjective sebagai inti, misalnya very happy.|adjective phrase
Prepositional phrase|Frasa yang diawali preposition, misalnya in the room.|prepositional phrase;of-phrase
Klausa mandiri|Klausa yang dapat berdiri sebagai kalimat lengkap.|independent clause;independent clauses;main clause;klausa utama;klausa mandiri
Klausa subordinat|Klausa yang bergantung pada unsur atau klausa lain.|subordinate clause;subordinate clauses;dependent clause;klausa bawahan
Declarative|Bentuk klausa yang biasanya dipakai untuk menyatakan informasi.|declarative;declaratives;deklaratif;statement
Interrogative|Bentuk klausa yang biasanya dipakai untuk bertanya.|interrogative;interrogatives;interogatif
Imperative|Bentuk klausa perintah atau instruksi, biasanya tanpa subjek tertulis.|imperative;imperatives;imperatif
Exclamation|Ungkapan seru yang menyatakan reaksi kuat.|exclamation;exclamative
Countable noun|Nomina yang dapat dihitung sebagai unit, misalnya a book, two books.|countable noun;count noun;countable;countability
Uncountable noun|Nomina yang biasanya tidak dihitung langsung, misalnya water atau advice.|uncountable noun;uncountable;mass noun;mass nouns
Common noun|Nomina yang menyebut kategori umum, misalnya city.|common noun;common nouns
Proper noun|Nomina nama khusus, misalnya Jakarta.|proper noun;proper nouns;proper name
Concrete noun|Nomina untuk sesuatu yang dapat dialami secara inderawi.|concrete noun;concrete nouns
Abstract noun|Nomina untuk gagasan, sifat, atau konsep.|abstract noun;abstract nouns
Collective noun|Nomina untuk suatu kelompok, misalnya team.|collective noun;collective nouns
Compound noun|Nomina gabungan, misalnya bus stop.|compound noun;compound nouns
Genitive|Bentuk yang menunjukkan kepemilikan atau hubungan, misalnya Rani's bag.|genitive;genitives;double genitive
Singular|Bentuk tunggal atau satu unit.|singular;tunggal
Plural|Bentuk jamak, biasanya lebih dari satu unit.|plural;plurals;jamak
Irregular form|Bentuk kata yang tidak mengikuti pola perubahan umum.|irregular;irregular form;irregular forms
Inflection|Perubahan bentuk kata untuk fungsi grammar tanpa membentuk kosakata baru.|inflection;infleksi
Derivation|Pembentukan kata baru dari kata dasar, misalnya happy menjadi happiness.|derivation;derivasi
Conversion|Perubahan kelas kata tanpa perubahan bentuk, misalnya email sebagai verba.|conversion
Prefix|Imbuhan di awal kata, misalnya un- pada unhappy.|prefix;prefixes;prefiks;awalan
Suffix|Imbuhan di akhir kata, misalnya -ness pada happiness.|suffix;suffixes;sufiks;akhiran
Article|Determiner a, an, atau the yang membantu menentukan rujukan nomina.|article;articles;artikel
Zero article|Tidak memakai a, an, atau the pada konteks tertentu.|zero article
Definite article|The, digunakan ketika referen dapat dikenali dalam konteks.|definite article;definite articles
Indefinite article|A atau an, digunakan untuk satu referen yang belum ditentukan secara khusus.|indefinite article;indefinite articles
Generic reference|Rujukan pada suatu kelas secara umum, bukan satu anggota tertentu.|generic reference;generic pronoun;generic
Referen|Orang, benda, atau konsep yang dirujuk oleh suatu ungkapan.|referen;referent
Quantifier|Kata penanda jumlah atau kuantitas, misalnya many, few, all.|quantifier;quantifiers;quantified
Partitive|Konstruksi yang menunjukkan bagian dari keseluruhan, misalnya a piece of.|partitive;partitives
Dummy it|It yang mengisi posisi subjek tanpa menunjuk benda tertentu, misalnya pada cuaca.|dummy it;subjek dummy;anticipatory it
Antecedent|Unsur yang dirujuk oleh pronoun atau ungkapan lain.|antecedent;antecedents
Reflexive pronoun|Kata ganti seperti myself yang merujuk kembali pada subjek atau memberi penekanan.|reflexive;reflexives
Reciprocal pronoun|Kata ganti hubungan timbal balik, misalnya each other.|reciprocal;reciprocal pronoun
Indefinite pronoun|Kata ganti dengan rujukan tidak spesifik, misalnya someone.|indefinite pronoun;indefinite pronouns
Possessive|Bentuk yang menunjukkan kepemilikan atau hubungan.|possessive
Substitution|Penggantian unsur yang sudah dipahami agar tidak diulang.|substitution;substitusi
Singular they|They untuk merujuk satu orang tanpa menyebut gender, atau sesuai pronoun orang tersebut.|singular they
Attributive adjective|Adjective yang menerangkan nomina secara langsung, misalnya a red car.|attributive
Predicative adjective|Adjective yang memberi sifat melalui verba penghubung, misalnya the car is red.|predicative
Linking verb|Verba yang menghubungkan subjek dengan deskripsi atau identitasnya, misalnya be atau seem.|linking verb;linking verbs
Gradability|Kemampuan suatu sifat memiliki tingkatan, misalnya cold, very cold, colder.|gradable;gradability
Degree modifier|Kata pengubah tingkat sifat, misalnya very atau slightly.|degree modifier;degree modifiers
Scope|Bagian kalimat yang dipengaruhi oleh suatu unsur, misalnya only atau not.|scope;lingkup makna;lingkup
Agreement|Kesesuaian bentuk gramatikal antara unsur, misalnya she works.|agreement;subject–verb agreement;subject-verb agreement
Auxiliary verb|Verba bantu untuk membentuk tense, pertanyaan, negasi, atau voice.|auxiliary;auxiliaries;auxiliary verb;kata kerja bantu
Do-support|Penggunaan do, does, atau did untuk negasi dan pertanyaan ketika diperlukan.|do-support
Inversion|Perubahan urutan biasa, sering dengan auxiliary sebelum subjek.|inversion;inversi
Negation|Bentuk yang menyatakan penyangkalan atau ketidakbenaran.|negation;negasi;negative;negatif
Negative polarity|Kecenderungan unsur seperti any atau ever muncul dalam konteks negatif atau nonafirmatif.|negative polarity;polarity
Double negative|Dua unsur negatif dalam konstruksi yang sama; maknanya bergantung pada variasi bahasa.|double negative;double negatives
Question tag|Pertanyaan pendek yang ditambahkan di akhir pernyataan, misalnya isn't it?|question tag;question tags
Wh-question|Pertanyaan dengan kata seperti who, what, where, atau how.|wh-question;wh-questions;wh-word;wh-words
Embedded question|Pertanyaan yang menjadi bagian dari klausa lain, biasanya dengan urutan pernyataan.|embedded question;embedded questions;indirect question;indirect questions;embedded interrogative
Tense|Bentuk gramatikal yang menempatkan situasi dalam hubungan waktu, misalnya present atau past.|tense;tenses
Aspect|Cara bahasa menggambarkan berlangsungnya atau keterkaitan waktu suatu situasi.|aspect;aspek
Base form|Bentuk dasar verba, misalnya go atau work.|base form;bare form;verb dasar;bentuk dasar
Past participle|Bentuk verba seperti gone atau worked yang dipakai pada perfect dan passive.|past participle;past participles;v3
Present participle|Bentuk -ing yang dipakai antara lain dalam progressive dan klausa nonfinit.|present participle
Participle|Bentuk verba yang dapat berfungsi dalam konstruksi nonfinit atau sebagai modifier.|participle;participles;participial
Stative verb|Verba yang menyatakan keadaan, seperti know atau own.|stative;stative verbs
Dynamic verb|Verba yang menyatakan tindakan atau proses, seperti run atau change.|dynamic verb;dynamic verbs
Present simple|Bentuk present untuk kebiasaan, fakta, dan keadaan tertentu.|present simple;simple present
Past simple|Bentuk past untuk peristiwa atau keadaan pada masa lalu.|past simple;simple past
Progressive|Aspek yang menyoroti proses berlangsung; biasanya be + -ing.|progressive;continuous
Perfect|Aspek yang menghubungkan situasi dengan titik waktu acuan; biasanya have + past participle.|perfect
Reference point|Titik waktu yang dipakai sebagai acuan untuk memahami waktu kejadian.|reference point;titik acuan
Modal verb|Verba bantu seperti can, must, atau might untuk kemampuan, kewajiban, kemungkinan, dan lainnya.|modal verb;modal verbs;modal
Modality|Cara menyatakan kemungkinan, keharusan, izin, atau sikap terhadap proposisi.|modality;modalitas
Deduction|Kesimpulan tentang kemungkinan berdasarkan petunjuk atau bukti.|deduction
Modal remoteness|Bentuk modal yang menandai jarak dari kepastian atau permintaan yang lebih sopan.|modal remoteness;remoteness
Prohibition|Larangan melakukan suatu tindakan.|prohibition
Obligation|Kewajiban melakukan suatu tindakan.|obligation
Transitive verb|Verba yang mengambil objek langsung dalam pemakaian tertentu.|transitive;transitif
Intransitive verb|Verba yang tidak mengambil objek langsung dalam pemakaian tertentu.|intransitive;intransitif
Ditransitive verb|Verba yang dapat mengambil dua objek, misalnya give someone a book.|ditransitive;ditransitif
Valency|Jumlah dan jenis unsur yang dipilih oleh suatu verba.|valency;valensi
Direct object|Objek langsung yang berkaitan dengan tindakan verba.|direct object;objek langsung
Indirect object|Objek yang biasanya menyatakan penerima, misalnya her dalam give her a book.|indirect object;objek tidak langsung
Phrasal verb|Gabungan verba dan particle dengan makna yang sering khusus, misalnya turn off.|phrasal verb;phrasal verbs;particle verb
Particle|Unsur kecil yang bergabung dengan verba, misalnya off dalam turn off.|particle;particles
Gerund|Bentuk -ing yang digunakan dalam fungsi seperti subjek atau objek.|gerund;gerunds
Infinitive|Bentuk dasar verba, dengan to atau tanpa to sesuai konstruksi.|infinitive;infinitives
Bare infinitive|Infinitive tanpa to, misalnya go setelah must.|bare infinitive
Causative|Konstruksi yang menunjukkan menyebabkan atau meminta sesuatu dilakukan.|causative
Voice|Cara hubungan subjek dan tindakan dinyatakan dalam bentuk active atau passive.|voice
Passive voice|Konstruksi yang menjadikan penerima tindakan sebagai subjek, biasanya be + past participle.|passive;passive voice
Active voice|Konstruksi biasa dengan subjek sebagai pelaku atau unsur utama tindakan.|active voice;active
Agent|Pelaku tindakan, sering muncul setelah by dalam konstruksi passive.|agent;agen
Anteriority|Hubungan waktu ketika suatu kejadian mendahului titik acuan lain.|anteriority;anterior
Raising|Konstruksi ketika subjek secara makna berasal dari klausa yang lebih rendah, misalnya She seems to know.|raising
Control|Konstruksi ketika pelaku infinitive dipahami dari unsur lain, misalnya She promised to go.|control
Relative clause|Klausa yang menerangkan nomina atau unsur sebelumnya.|relative clause;relative clauses;klausa relatif
Reduced relative|Klausa relatif yang dipadatkan, misalnya people waiting outside.|reduced relative;reduced relatives
Participle adjunct|Klausa participle yang memberi keterangan tambahan pada klausa utama.|participle adjunct;participle adjuncts
Coordination|Penggabungan unsur setara dengan kata seperti and atau but.|coordination;koordinasi;coordinating conjunction
Subordinator|Penghubung yang memperkenalkan klausa bergantung, misalnya because.|subordinator;subordination
Content clause|Klausa yang menyampaikan isi pikiran, pernyataan, atau pertanyaan.|content clause;content clauses;that-clause;noun clause;noun clauses
Relative pronoun|Kata ganti pembuka klausa relatif, misalnya who atau which.|relative pronoun;relative pronouns
Concession|Pengakuan terhadap fakta yang berlawanan dengan klaim utama.|concession;concessions;konsesi
Conditional|Konstruksi syarat dan akibat, sering memakai if.|conditional;conditionals
Hypothetical|Situasi yang dibayangkan, belum tentu nyata.|hypothetical;hipotetis
Extraposition|Pemindahan unsur berat ke akhir klausa, sering dengan it di posisi awal.|extraposition
Ellipsis|Penghilangan unsur yang dapat dipahami dari konteks.|ellipsis;elipsis
Fronting|Memindahkan unsur ke awal kalimat untuk fokus atau penekanan.|fronting
End weight|Kecenderungan menempatkan unsur panjang atau kompleks di akhir kalimat.|end weight
Cleft sentence|Kalimat yang memecah informasi untuk menonjolkan satu unsur, misalnya It was Rani who called.|cleft;cleft sentences
Information structure|Pengaturan informasi lama, baru, dan fokus dalam kalimat.|information structure
Anaphora|Rujukan kembali pada unsur yang sudah disebut.|anaphora;anafora
Cataphora|Rujukan ke unsur yang baru akan disebut setelahnya.|cataphora;katafora
Deixis|Rujukan yang bergantung pada konteks penutur, misalnya here, now, this.|deixis
Cohesion|Hubungan bahasa antarkalimat, misalnya melalui rujukan dan kata penghubung.|cohesion;kohesi;cohesive
Coherence|Keterpaduan gagasan sehingga teks mudah diikuti secara logis.|coherence;koherensi;coherent
Conjunctive adverb|Adverb penghubung ide, misalnya however atau therefore.|conjunctive adverb;conjunctive adverbs
Capitalization|Penggunaan huruf kapital sesuai aturan penulisan.|capitalization;kapitalisasi
Contraction|Bentuk singkat gabungan kata, seperti don't dari do not.|contraction;contractions;kontraksi
Apostrophe|Tanda ' untuk menunjukkan kepemilikan atau huruf yang dihilangkan.|apostrophe;apostrophes;apostrof
Comma splice|Penggabungan dua klausa mandiri hanya dengan koma dalam tulisan formal.|comma splice;comma splices
Run-on sentence|Dua klausa mandiri yang digabung tanpa pemisah atau penghubung tepat.|run-on;run-ons
Sentence fragment|Potongan kalimat yang belum menjadi klausa mandiri lengkap.|fragment;fragments
Dangling modifier|Modifier dengan unsur yang dimaksud tidak jelas atau tidak sesuai.|dangling modifier;dangling participle;dangling participles
Nominalization|Pembentukan atau penggunaan nomina untuk menyatakan proses atau sifat.|nominalization;nominalisasi
Register|Ragam bahasa yang sesuai dengan situasi, tujuan, dan hubungan penutur.|register;formal register;academic register
Dialect|Variasi bahasa menurut wilayah atau kelompok penutur.|dialect;dialek
Discourse marker|Ungkapan yang mengatur alur wacana, seperti well atau anyway.|discourse marker;discourse markers
Apposition|Dua frasa nomina yang menjelaskan rujukan yang sama.|apposition
Reported speech|Penyampaian kembali ucapan orang lain tanpa harus mengutip kata persis.|reported speech;reporting speech
Backshift|Penyesuaian tense ke bentuk lampau dalam konteks pelaporan tertentu.|backshift
Mood|Bentuk grammar yang berkaitan dengan pernyataan, perintah, atau situasi nonnyata.|mood
Indicative|Bentuk mood yang lazim untuk menyatakan atau bertanya tentang fakta.|indicative
Subjunctive|Bentuk grammar untuk permintaan, saran, atau keadaan hipotetis tertentu.|subjunctive
Irrealis|Bentuk yang menyatakan keadaan tidak aktual, seperti were dalam If I were.|irrealis
Parallelism|Pemakaian struktur gramatikal yang sepadan untuk unsur setara.|parallelism;parallel structure;parallel
Punctuation|Tanda baca yang membantu mengatur struktur dan makna tulisan.|punctuation;tanda baca
Hyphen|Tanda hubung pendek (-) untuk membentuk atau menggabungkan kata tertentu.|hyphen;hyphens
Dash|Tanda pisah yang memisahkan sisipan atau memberi penekanan.|dash;dashes
Parentheses|Tanda kurung untuk informasi tambahan.|parentheses;parenthesis
Collocation|Gabungan kata yang lazim digunakan bersama, seperti make a decision.|collocation;collocations;kolokasi
Word family|Kelompok kata yang berkaitan melalui akar kata, misalnya act, action, active.|word family;word families
Polysemy|Satu kata yang mempunyai beberapa makna terkait.|polysemy
Idiom|Ungkapan yang maknanya tidak selalu dapat ditebak dari arti setiap kata.|idiom;idioms;idiomatis
Literal meaning|Makna langsung kata atau ungkapan.|literal meaning;literal
Nuance|Perbedaan halus dalam makna, nada, atau penggunaan.|nuance;nuansa
Hedging|Bahasa yang membatasi kepastian klaim, misalnya may atau tends to.|hedging;hedge
Inference|Kesimpulan yang ditarik dari petunjuk, meski tidak ditulis langsung.|inference;infer;inferensi
Implication|Makna atau akibat yang tersirat.|implication;implied meaning;imply;implikasi
Explicit evidence|Bukti yang dinyatakan langsung dalam teks atau ucapan.|explicit evidence;bukti eksplisit
Main idea|Gagasan utama yang merangkum inti bagian teks.|main idea;gagasan utama
Supporting detail|Informasi yang menjelaskan atau mendukung gagasan utama.|supporting detail;supporting details;detail pendukung
Skimming|Membaca cepat untuk menangkap gagasan umum.|skimming;skim
Scanning|Mencari informasi tertentu tanpa membaca setiap kata.|scanning;scan
Tone|Sikap atau nuansa yang terasa dari pilihan bahasa penulis.|tone;nada
Stance|Posisi atau sikap penulis terhadap suatu klaim.|stance
Claim|Pernyataan yang diajukan untuk didukung atau diperdebatkan.|claim;klaim
Counterclaim|Klaim yang menentang atau membatasi klaim lain.|counterclaim;counterclaims;klaim tandingan
Rebuttal|Tanggapan terhadap keberatan dengan alasan atau bukti.|rebuttal;sanggahan
Evidence|Informasi yang mendukung atau menguji klaim.|evidence;bukti
Argumentation|Pengembangan posisi melalui alasan, bukti, dan tanggapan.|argumentation;argumentasi;argument structure
Premise|Pernyataan dasar yang dipakai untuk membangun kesimpulan.|premise;premis
Paraphrase|Menyatakan kembali gagasan dengan susunan kata sendiri tanpa mengubah makna.|paraphrase;paraphrases;paraphrasing;parafrasa
Summary|Ringkasan gagasan pokok tanpa rincian yang tidak perlu.|summary;summarizing;ringkasan
Synthesis|Menggabungkan informasi dari beberapa sumber menjadi pemahaman baru.|synthesis;sintesis
Citation|Keterangan sumber gagasan, data, atau kutipan.|citation;sitasi
Signposting|Penanda alur gagasan, seperti first, however, dan in conclusion.|signposting;signpost
Transcript|Naskah tertulis dari ucapan atau rekaman.|transcript;transkrip
Note-taking|Mencatat inti informasi untuk membantu pemahaman.|note-taking;note taking;catatan
TTS|Text-to-speech: perangkat membacakan teks menggunakan suara sintetis.|TTS;text-to-speech;suara sintetis
Topic sentence|Kalimat yang memperkenalkan gagasan utama paragraf.|topic sentence;topic and support
Outline|Kerangka urutan gagasan sebelum menulis.|outline;kerangka
Thesis statement|Pernyataan posisi atau gagasan utama yang dikembangkan dalam esai.|thesis statement;thesis
Task response|Sejauh mana jawaban membahas pertanyaan dan mengembangkan posisi.|task response
Task achievement|Sejauh mana tulisan memenuhi tugas yang diminta.|task achievement
Lexical resource|Keluasan, ketepatan, dan keluwesan penggunaan kosakata.|lexical resource
Grammatical range and accuracy|Keragaman struktur grammar dan ketepatan penggunaannya.|grammatical range;grammatical accuracy
Proofreading|Pemeriksaan akhir untuk ejaan, tanda baca, dan kesalahan kecil.|proofreading;proofread
Editing|Perbaikan susunan, kejelasan, dan ketepatan tulisan.|editing;edit
Concision|Penyampaian gagasan secara ringkas tanpa membuang makna penting.|concision;concise
Fluency|Kelancaran berbicara dengan alur yang mudah diikuti.|fluency;kelancaran
Pronunciation|Cara menghasilkan bunyi kata dan kalimat agar dapat dipahami.|pronunciation;pelafalan
Minimal pair|Dua kata yang berbeda pada satu bunyi, misalnya ship dan sheep.|minimal pair;minimal pairs
Consonant|Bunyi bahasa dengan hambatan aliran udara tertentu.|consonant;consonants;konsonan
Vowel|Bunyi vokal yang dihasilkan dengan aliran udara relatif bebas.|vowel;vowels;vokal
Word stress|Penekanan pada suku kata tertentu dalam satu kata.|word stress
Sentence stress|Penekanan kata tertentu untuk makna atau fokus kalimat.|sentence stress
Intonation|Pola naik turun nada dalam ucapan.|intonation;intonasi
Weak form|Pelafalan lemah kata fungsi saat tidak ditekankan.|weak form;weak forms
Connected speech|Cara bunyi saling terhubung dalam ucapan alami.|connected speech
Thought group|Kelompok kata yang diucapkan sebagai satu unit gagasan.|thought group;thought groups
Syllable|Satuan bunyi dalam kata, biasanya berpusat pada satu vokal.|syllable;syllables;suku kata
IPA|Alfabet Fonetik Internasional untuk menuliskan bunyi ujaran.|IPA
Turn-taking|Cara mengambil dan memberi giliran berbicara dalam diskusi.|turn-taking
Clarification|Permintaan atau pemberian penjelasan agar pesan lebih jelas.|clarification;klarifikasi
Pragmatic meaning|Makna yang dipahami dari konteks dan maksud penutur, bukan kata saja.|pragmatic;pragmatics;pragmatik
STAR|Kerangka Situation, Task, Action, Result untuk menjelaskan pengalaman.|STAR response;STAR responses;STAR
Overview|Ringkasan pola atau tren utama, bukan rincian setiap angka.|overview
Trend|Arah perubahan data sepanjang waktu.|trend;trends;tren
Percentage point|Selisih langsung antara dua persentase.|percentage point;percentage points;poin persentase
Proportion|Bagian dari keseluruhan yang dinyatakan sebagai perbandingan.|proportion;proporsi
Median|Nilai tengah setelah data diurutkan.|median
Mean|Rata-rata aritmetika, yaitu jumlah nilai dibagi jumlah data.|mean
Outlier|Nilai yang jauh berbeda dari sebagian besar data.|outlier
Baseline|Nilai atau keadaan awal yang digunakan sebagai pembanding.|baseline
Sample|Bagian populasi yang diambil untuk diamati atau diteliti.|sample;sampel
Population|Seluruh kelompok sasaran yang ingin diteliti.|population;populasi
Correlation|Hubungan statistik antara variabel, belum tentu sebab-akibat.|correlation;korelasi
Causation|Hubungan ketika perubahan satu faktor menyebabkan perubahan faktor lain.|causation;causal;kausalitas;sebab-akibat
Confounder|Faktor lain yang dapat mengaburkan hubungan antarvariabel.|confounder;confounding;perancu
Hypothesis|Dugaan yang dapat diuji menggunakan bukti.|hypothesis;hypotheses;hipotesis
Validity|Sejauh mana bukti mendukung interpretasi hasil pengukuran.|validity;validitas
Reliability|Konsistensi hasil pengukuran dalam kondisi yang sebanding.|reliability;reliabilitas
Bias|Penyimpangan sistematis yang dapat memengaruhi hasil.|bias
Intervention|Tindakan atau program yang diterapkan untuk menghasilkan perubahan.|intervention;intervensi
Pilot study|Penelitian awal berskala kecil untuk mencoba metode atau program.|pilot study;pilot programme;pilot program
Uncertainty|Batas pengetahuan atau kepastian dalam suatu estimasi.|uncertainty;ketidakpastian
Self-selection|Peserta memilih sendiri kelompok atau kegiatan yang diikuti.|self-selection
Feasibility|Kelayakan suatu rencana untuk dilaksanakan dengan sumber daya tersedia.|feasibility;feasible;kelayakan
Rubric|Panduan kriteria untuk menilai kualitas jawaban.|rubric;rubrik
Self-review|Pemeriksaan mandiri terhadap jawaban dengan contoh atau kriteria.|self-review;self-assessment
Placement test|Tes awal untuk menyaring kebutuhan belajar, bukan sertifikasi kemampuan.|placement test;placement
Calibration|Penyesuaian atau pengujian pengukuran terhadap bukti pembanding.|calibration;calibrated;kalibrasi
Word limit|Batas jumlah kata yang diizinkan dalam jawaban.|word limit;batas kata
Task type|Jenis tugas dengan cara pengerjaan dan tujuan tertentu.|task type;task types
IELTS Academic|Ujian bahasa Inggris untuk konteks akademik dengan empat keterampilan.|IELTS Academic;IELTS
TOEFL iBT|Ujian bahasa Inggris berbasis komputer untuk konteks akademik dan kampus.|TOEFL iBT;TOEFL
TOEIC|Ujian kemampuan bahasa Inggris untuk komunikasi dalam lingkungan kerja.|TOEIC
Statement of purpose|Tulisan aplikasi yang menjelaskan tujuan akademik, kesiapan, dan kecocokan program.|statement of purpose;SOP
Research proposal|Rencana penelitian yang menjelaskan pertanyaan, metode, dan kelayakan.|research proposal;proposal penelitian
Kewajiban|Hal yang harus dilakukan sesuai aturan atau keadaan.|kewajiban;must;have to
Saran|Anjuran tindakan yang dianggap baik atau sesuai.|saran;ought to;had better
Fare|Tarif yang dibayar untuk perjalanan, misalnya bus atau kereta.|fare;fares
Notice|Pengumuman singkat berisi informasi atau aturan yang perlu diperhatikan.|notice;notices;pengumuman
Deadline|Batas waktu terakhir untuk memenuhi tugas atau permintaan.|deadline;deadlines;batas waktu
Exception|Keadaan yang tidak mengikuti aturan umum.|exception;exceptions;pengecualian
Sequence|Urutan kejadian atau langkah yang harus diikuti.|sequence;urutan
Direction|Petunjuk posisi atau jalur menuju tempat tertentu.|direction;directions;petunjuk arah
Greeting|Ungkapan untuk menyapa seseorang.|greeting;greetings;salam
Request|Permintaan agar seseorang melakukan sesuatu atau memberi informasi.|request;requests;permintaan
Offer|Tawaran bantuan, barang, atau kesempatan kepada seseorang.|offer;offers;tawaran
Order|Permintaan untuk membeli makanan atau barang dalam konteks layanan.|memesan;pesanan
Appointment|Janji pertemuan pada waktu yang disepakati.|appointment;appointments;janji
Reschedule|Mengatur kembali waktu kegiatan atau pertemuan.|reschedule;rescheduling
Action item|Tugas konkret yang harus dilakukan setelah rapat.|action item;action items
Complaint|Pernyataan tentang masalah atau ketidakpuasan yang perlu ditangani.|complaint;complaints;keluhan
Classroom vocabulary|Kosakata benda dan instruksi yang sering digunakan di kelas.|classroom words
Instruction word|Kata perintah pada tugas yang menentukan apa yang harus dijawab.|instruction word;instruction words
Invoice|Dokumen yang mencantumkan tagihan, barang atau layanan dan jumlah pembayaran.|invoice;invoices
Retention|Kemampuan mempertahankan peserta agar tetap mengikuti program.|retention
Not Given|Informasi yang tidak cukup untuk menyatakan sebuah klaim benar atau salah berdasarkan teks.|not given
Discussion|Pertukaran pendapat dengan alasan dan tanggapan yang relevan.|discussion;diskusi;discuss both views
Interview|Percakapan berbentuk pertanyaan dan jawaban untuk memperoleh informasi.|interview;wawancara
Spontaneous response|Jawaban yang disusun saat berbicara, bukan naskah hafalan.|spontan;spontaneous
Narrative|Penyampaian rangkaian kejadian secara teratur.|narrative;narasi
Author purpose|Tujuan penulis, misalnya menjelaskan, meyakinkan atau memberi instruksi.|author purpose;author's purpose;tujuan penulis
Informal language|Ragam bahasa untuk situasi santai atau akrab.|informal language;informal
Formal language|Ragam bahasa yang sesuai untuk komunikasi resmi atau akademik.|formal language;formal email
Time expression|Ungkapan penanda waktu seperti yesterday atau at nine.|time expression;time expressions
Proposition|Isi pernyataan yang dapat dipertimbangkan benar atau salah.|proposition;proposisi
Singular agreement|Kesesuaian bentuk verba dengan subjek tunggal.|singular agreement
Mandative|Konstruksi yang menyatakan permintaan, tuntutan, atau rekomendasi.|mandative
Ambiguity|Keadaan ketika satu ungkapan memungkinkan lebih dari satu tafsir.|ambiguity;ambiguous;ambiguitas
Politeness|Pilihan bahasa yang mempertimbangkan hubungan dan kenyamanan lawan bicara.|politeness;sopan
'''
TERMS=[]
for line in _DATA.strip().splitlines():
    title,definition,aliases=line.split('|')
    TERMS.append((title,definition,tuple(sorted(set([title.lower(),*aliases.lower().split(';')]),key=len,reverse=True))))
# Compile combined expressions once; longest terms first to retain the more precise meaning.
ALIASES={a:(title,definition) for title,definition,aliases in TERMS for a in aliases}
_PATTERN=re.compile(r'(?<![\w-])(?:'+ '|'.join(re.escape(a) for a in sorted(ALIASES,key=len,reverse=True))+r')(?![\w-])',re.IGNORECASE)
_SKILL={
 'Grammar':('Pola grammar','Susunan kata dan bentuk yang dipakai untuk menyampaikan makna.'),
 'Vocabulary':('Konteks','Situasi atau kalimat yang membantu menentukan arti kata.'),
 'Reading':('Gagasan utama','Inti informasi yang disampaikan oleh teks.'),
 'Listening':('Kata kunci','Kata penting yang membantu menangkap isi ucapan.'),
 'Writing':('Revisi','Perbaikan isi dan susunan tulisan setelah membuat draf.'),
 'Speaking':('Respons','Jawaban lisan yang sesuai dengan pertanyaan atau situasi.'),
 'Pronunciation':('Pelafalan','Cara mengucapkan bunyi dan kata agar mudah dipahami.'),
 'Functional English':('Konteks komunikasi','Situasi dan tujuan yang menentukan ungkapan yang sesuai.'),
 'TOEFL':('Latihan format','Latihan mengenali jenis tugas, bukan skor ujian resmi.'),
 'IELTS':('Latihan format','Latihan mengenali jenis tugas, bukan skor ujian resmi.'),
 'TOEIC':('Latihan format','Latihan mengenali jenis tugas, bukan skor ujian resmi.'),
 'Scholarship':('Bukti pengalaman','Contoh tindakan nyata yang mendukung klaim dalam aplikasi.')}

def _flatten(value):
    if isinstance(value,str):return value
    if isinstance(value,dict):return ' '.join(_flatten(v) for v in value.values())
    if isinstance(value,(list,tuple)):return ' '.join(_flatten(v) for v in value)
    return ''

@lru_cache(maxsize=1024)
def _match(text):
    return tuple(dict.fromkeys(ALIASES[m.group(0).lower()] for m in _PATTERN.finditer(text)))

def for_lesson(row):
    # Only pedagogical prose (not quiz or answer keys). Avoid reading/listening passages
    # because those may form part of assessment, and avoid needless vocabulary clutter.
    prose=' '.join(_flatten(row.get(k)) for k in ('title','body','explanation','steps','examples','contrast','hook','rule','layout','mistake'))
    pairs=list(_match(prose))
    # Lexical teaching cards provide additional terms already explained within this lesson.
    for x in row.get('lexical',[]):
        if len(pairs)>=18:break
        pair=(x['word'],x['meaning'])
        if pair[0].casefold() not in {p[0].casefold() for p in pairs}:pairs.append(pair)
    if not pairs:
        pairs=[_SKILL.get(row.get('skill'),('Konteks','Situasi yang membantu memahami makna atau penggunaan bahasa.'))]
    return [{'term':t,'definition':d} for t,d in pairs]
