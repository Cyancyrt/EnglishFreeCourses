"""Pack screenshots from the actual browser workflows as PNG for README."""
from pathlib import Path
from PIL import Image
import argparse
ROOT=Path(__file__).resolve().parents[1]
NAMES={'dashboard':'release_dashboard','lesson':'web_reader_lesson','lesson-rules':'web_reader_rules','dictionary':'web_reader_dictionary','vocabulary':'web_reader_vocab','toefl':'toefl_center','ielts':'ielts_center','toeic':'toeic_center','mock':'mock_center','analytics':'intelligence','mobile-lesson':'web_reader_mobile','mobile-vocabulary':'pronunciation_mobile','mobile-essay':'exam_essay_mobile','mobile-unsure':'exam_ragu_mobile','mobile-results':'exam_results_mobile','mobile-rules':'web_reader_mobile_rules'}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--source',type=Path,default=ROOT/'output/browser');a=p.parse_args();dest=ROOT/'docs/previews';dest.mkdir(parents=True,exist_ok=True)
 for name,src in NAMES.items():
  with Image.open(a.source/(src+'.png')) as im:
   im=im.convert('RGB');im.thumbnail((1040,1000));im=im.quantize(colors=128,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE);im.save(dest/(name+'.png'),optimize=True)
 print('Preview assets:',len(NAMES),sum((dest/(p+'.png')).stat().st_size for p in NAMES),'bytes')
