"""Convert actual browser screenshots into small README WebP images (requires Pillow)."""
from pathlib import Path
from PIL import Image
import argparse
ROOT=Path(__file__).resolve().parents[1]
NAMES={'dashboard':'release_dashboard','lesson':'lesson_plus','dictionary':'dictionary_plus','toefl':'toefl_center','ielts':'ielts_center','toeic':'toeic_center','mock':'mock_center','analytics':'intelligence','mobile-lesson':'mobile_lesson_top','mobile-vocabulary':'pronunciation_mobile','mobile-essay':'exam_essay_mobile','mobile-unsure':'exam_ragu_mobile','mobile-results':'exam_results_mobile','mobile-rules':'mobile_lesson_rule'}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--source',type=Path,default=ROOT/'output/browser');a=p.parse_args();dest=ROOT/'docs/previews';dest.mkdir(parents=True,exist_ok=True)
 for name,src in NAMES.items():
  with Image.open(a.source/(src+'.png')) as im:
   # Preserve full page except desktop lesson, which displays the first viewport.
   if name=='lesson':im=im.crop((0,0,im.width,min(1000,im.height)))
   im=im.convert('RGB');im.thumbnail((960,1000));im.save(dest/(name+'.webp'),'WEBP',quality=68,method=6)
 print('Preview assets:',len(NAMES),sum(p.stat().st_size for p in dest.glob('*.webp')),'bytes')
