"""Optional rebuild of the 1,000 candidate words, using installed TextBlob ranking.
No frequency counts copied; ranking source is mixed provenance and needs review.
Bundled CSV is sufficient for normal use; this script is optional.
"""
import csv, sqlite3, pathlib,re,json,importlib.util
ROOT=pathlib.Path(__file__).resolve().parent

def main():
 p=ROOT/'data'; spec=importlib.util.find_spec('textblob')
 if not spec:raise RuntimeError('TextBlob needed only for candidate regeneration')
 f=pathlib.Path(spec.origin).parent/'en/en-spelling.txt'; frequency=[]
 for line in f.read_text(encoding='utf-8').splitlines():
  if line.startswith(';') or not line.strip():continue
  w,n=line.split();frequency.append((int(n),w))
 with sqlite3.connect(ROOT/'output/content.sqlite') as db:
  pron={r[0] for r in db.execute("SELECT lookup_key FROM learning_catalog l JOIN content c ON c.id=l.content_id WHERE c.kind='pronunciation'")}
  pos={r[0] for r in db.execute("SELECT lookup_key FROM learning_catalog l JOIN content c ON c.id=l.content_id WHERE c.kind='pos_lexicon' AND json_extract(c.payload_json,'$.pos_tag') NOT LIKE 'NNP%'")}
 with (p/'starter_words_v011.csv').open(encoding='utf-8') as f:rows=list(csv.DictReader(f))
 seen={r['word'] for r in rows}
 for _,word in sorted(frequency,key=lambda a:(-a[0],a[1])):
  if len(rows)>=1000:break
  if word in seen or not re.fullmatch('[a-z]{3,18}',word) or word not in pron or word not in pos:continue
  seen.add(word);rows.append({'word':word,'topic':'frequency_candidate'})
 with (p/'starter_words.csv').open('w',newline='',encoding='utf-8') as out:
  w=csv.DictWriter(out,fieldnames=['word','topic']);w.writeheader();w.writerows(rows)
 print('Candidate words:',len(rows))
if __name__=='__main__':main()
