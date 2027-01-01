import os,sys,json,re,subprocess,hashlib,statistics as st
from pathlib import Path
from collections import Counter,defaultdict
task=os.environ['TASK']
base=Path('veri/video_analiz')
read=lambda p:json.loads(p.read_bytes())
if task=='zaman':
 from video_sonuc import norm,winner
 rows=[]
 for p in sorted(Path('veri/tahminler_10dk').glob('2026*.json')):
  day=p.stem.replace('-','')
  for a in read(p)['kosular'].values():
   k=day+'_'+norm(a['hip'])+'_'+str(a['kosu'])
   v=base/(k+'.json')
   if not v.exists() or not a.get('secim_ilk3'):continue
   w=winner(k,read(v))
   if not w or w['kaynak']!='TJK':continue
   odds={norm(h['ad']):h.get('p_birlesik10') for h in a['atlar']}
   if not all(odds.values()) or norm(w['ad']) not in odds:continue
   picks=list(map(norm,a['secim_ilk3']))
   rows.append((day,k,odds,norm(w['ad']),picks,a['olusturma_tr'],a['saat']))
 print('AUDIT',len(rows),len(set(r[1] for r in rows)),sum(r[5][11:16]>=r[6].replace('.',':').zfill(5) for r in rows))
 import math,datetime
 for gap in (0,1,3,7):
  scores=[]
  for day,k,o,w,p,tm,start in rows:
   if day<'20261215' or tm[11:16]>=start.replace('.',':').zfill(5):continue
   cut=(datetime.datetime.strptime(day,'%Y%m%d')-datetime.timedelta(days=gap)).strftime('%Y%m%d')
   train=[r for r in rows if r[0]<cut and r[5][11:16]<r[6].replace('.',':').zfill(5)]
   def loss(d,y,b):return math.log(sum(x**b for x in d.values()))-b*math.log(d[y])
   power=min([1,.8,.9,1.1,1.2],key=lambda b:sum(loss(r[2],r[3],b) for r in train))
   scores.append((p[0]==w,w in p,loss(o,w,1),loss(o,w,power),power))
  print('GAP',gap,len(scores),list(map(st.mean,zip(*scores))))
 sys.exit()
if task=='takip':
 import trackflow,inspect,pkgutil
 for m in pkgutil.walk_packages(trackflow.__path__,'trackflow.'):
  if 'byte' in m.name:
   mod=__import__(m.name,fromlist=['x'])
   for name,cls in vars(mod).items():
    if inspect.isclass(cls) and 'byte' in name.lower():print(name,m.name,inspect.signature(cls),inspect.signature(cls.update))
 sys.exit()
import numpy as np
from video_ses import races,events
def clips():
 for k in ('20260315_ADANA_2','20260101_ANTALYA_1','20260101_ANTALYA_2','20260101_ANTALYA_3','20260101_ANTALYA_4'):
  try:
   d,c,n=k.split('_')
   v=read(base/(k+'.json'))
   if k=='20260315_ADANA_2':url='https://video-cdn.tjk.org/videoftp/2026/3/26031512.mp4'
   else:
    r=next(r for r in races(d,c) if int(r['NO'])==int(n))
    url=(r.get('VIDEO') or r.get('emiVideoUrl') or '').replace('http:','https:')
   assert re.fullmatch(r'https://(video-cdn[.]tjk[.]org|tjk-vod[.]ercdn[.]net)/videoftp/[a-zA-Z0-9/_-]+[.]mp4',url)
   p=Path(os.environ['RUNNER_TEMP'])/(k+'.mp4')
   subprocess.run(['curl','-fsS','--max-time','90','--max-filesize','130000000','-o',str(p),url],check=True)
   print('CLIP',k,v['okunan_saniye'])
   yield p,{int(h['NO']):h for h in v['atlar']}
  except Exception as e:print('SKIP',k,type(e).__name__)
if task=='ocr':
 import cv2,easyocr
 reader=easyocr.Reader(['en'],gpu=False,detector=False)
 for p,h in clips():
  cap=cv2.VideoCapture(str(p))
  counts=Counter()
  for t in range(5,125,5):
   cap.set(cv2.CAP_PROP_POS_MSEC,1000*t+500)
   ok,img=cap.read()
   if not ok:break
   img=cv2.resize(img,(864,486))
   for n,a in h.items():
    pos=a['saniye_sira'].get(str(t))
    if not pos or any(a['saniye_sira'].get(str(t+j))!=pos for j in (-1,1)):continue
    x=240+(int(pos)-1)*56
    tile=cv2.resize(img[380:407,x-21:x+21],(126,81))
    out=reader.recognize(cv2.cvtColor(tile,cv2.COLOR_BGR2GRAY),allowlist='0123456789')
    counts['stable']+=1
    if out and out[0][2]>=.8:counts['agree' if out[0][1]==str(n) else 'disagree']+=1
  print('OCR',p.stem,counts)
else:
 import whisperx,torch
 from faster_whisper import WhisperModel
 model=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=3)
 align,meta=whisperx.load_align_model(language_code='tr',device='cpu',model_name='mpoyraz/wav2vec2-xls-r-300m-cv7-turkish')
 for p,h in clips():
  a=whisperx.load_audio(str(p))
  segs=list(model.transcribe(a,language='tr',word_timestamps=True,vad_filter=False,no_speech_threshold=None,condition_on_previous_text=False,beam_size=3)[0])
  old=[(w.word,w.start,w.end) for s in segs for w in s.words or []]
  result=whisperx.align([dict(start=s.start,end=s.end,text=s.text) for s in segs],align,meta,a,'cpu')
  new=[(w['word'],w['start'],w['end']) for w in result['word_segments'] if 'start' in w and 'end' in w]
  for label,words in [('old',old),('new',new)]:
   cnt=Counter()
   for n,kind,start,end,score in events(words,h):
    pos={'lider':1,'liderligi_aldi':1,'ikinci':2}.get(kind)
    if not pos or not score:continue
    vals=[v for t,v in h[n]['saniye_sira'].items() if int(start)<=int(t)<=int(end)]
    cnt['events']+=1
    if vals:cnt['match' if pos in vals else 'miss']+=1
   print('ALIGN',p.stem,label,len(words),cnt)
