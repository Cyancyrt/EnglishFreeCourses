import cmudict, csv, json, hashlib, pathlib, shutil, importlib.metadata
root=pathlib.Path(__file__).resolve().parent
src=pathlib.Path(cmudict.__file__).parent/'data'
(root/'licenses').mkdir(exist_ok=True); (root/'data').mkdir(exist_ok=True)
shutil.copyfile(src/'LICENSE',root/'licenses/CMUdict.txt')
shutil.copyfile(src/'cmudict.dict',root/'data/cmudict.dict')
entries=cmudict.dict(); version=importlib.metadata.version('cmudict')
with (root/'data/pronunciation.csv').open('w',encoding='utf-8',newline='') as f:
 w=csv.writer(f); w.writerow(['word','variant','arpabet','syllables','source_id','license'])
 for word, variants in sorted(entries.items()):
  for i, phones in enumerate(variants,1):
   w.writerow([word,i,' '.join(phones),sum(p[-1:].isdigit() for p in phones),'cmudict','LicenseRef-CMUdict'])
p=root/'data/pronunciation.csv'
print(json.dumps({'source':'CMUdict','package_version':version,'words':len(entries),'pronunciations':sum(map(len,entries.values())),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'origin':'installed package, not live scraping'},indent=2))
