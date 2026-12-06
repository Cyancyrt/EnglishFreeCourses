"""Broad American English IPA derived from CMUdict, not a new phonetic source.
CMUdict lacks syllable boundaries; stress placement uses an approximate onset heuristic.
"""
import re
VOWELS={'AA':'ɑ','AE':'æ','AH':'ʌ','AO':'ɔ','AW':'aʊ','AY':'aɪ','EH':'ɛ','ER':'ɝ','EY':'eɪ','IH':'ɪ','IY':'i','OW':'oʊ','OY':'ɔɪ','UH':'ʊ','UW':'u'}
CONSONANTS=dict(zip('B CH D DH F G HH JH K L M N NG P R S SH T TH V W Y Z ZH'.split(),'b tʃ d ð f ɡ h dʒ k l m n ŋ p ɹ s ʃ t θ v w j z ʒ'.split()))
ONSETS=set(CONSONANTS)-{'NG'}
ONSETS.update('P R|B R|T R|D R|K R|G R|F R|TH R|SH R|P L|B L|K L|G L|F L|S L|S M|S N|S P|S T|S K|S W|K W|T W|D W|G W|P Y|B Y|T Y|D Y|K Y|G Y|F Y|V Y|HH Y|M Y|N Y|L Y|S Y|S P R|S T R|S K R|S P L|S K L|S K W'.split('|'))

def to_ipa(raw):
    if not isinstance(raw,str):return None
    phones=raw.upper().split();parsed=[];vowels=[]
    for i,p in enumerate(phones):
        m=re.fullmatch(r'([A-Z]+)([012])?',p)
        if not m:return None
        key,stress=m.groups()
        if key in VOWELS and stress is not None:
            vowels.append((i,stress));parsed.append('ə' if key=='AH' and stress=='0' else 'ɚ' if key=='ER' and stress=='0' else VOWELS[key])
        elif key in CONSONANTS and stress is None:parsed.append(CONSONANTS[key])
        else:return None
    if not vowels:return None
    marks={};previous=-1
    for i,stress in vowels:
        start=previous+1
        # Maximum valid onset; initial consonants all belong to first syllable.
        if previous>=0:
            start=i
            for j in range(previous+1,i):
                if ' '.join(phones[j:i]) in ONSETS:start=j;break
        if len(vowels)>1 and stress in ('1','2'):marks[start]='ˈ' if stress=='1' else 'ˌ'
        previous=i
    return '/'+''.join(marks.get(i,'')+p for i,p in enumerate(parsed))+'/'

def ipa_variants(values):return list(dict.fromkeys(x for v in values if (x:=to_ipa(v))))

import hashlib
from pathlib import Path
from .core import ROOT

def audio_path(word,root=ROOT):
    if not isinstance(word,str) or not 0<len(word)<=120 or not word.strip() or any(ord(c)<32 for c in word):return None
    folder=Path(root)/'data/pronunciation_audio'
    path=folder/(hashlib.sha256(word.casefold().encode('utf8')).hexdigest()+'.wav')
    if path.is_symlink() or not path.is_file() or path.stat().st_size>2*1024**2:return None
    return path

def audio_url(word):
    from urllib.parse import urlencode
    return '/api/pronunciation?'+urlencode({'word':word}) if audio_path(word) else None
