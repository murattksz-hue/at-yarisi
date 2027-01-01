import os,sys,json,re,subprocess,hashlib,statistics as st
from pathlib import Path
from collections import Counter,defaultdict
task=os.environ['TASK']
base=Path('veri/video_analiz')
read=lambda p:json.loads(p.read_bytes())
import numpy as np
from video_ses import races,events
def clips():
 for k in ('20260416_ANKARA_1','20260402_IZMIR_1','20260729_ISTANBUL_5'):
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
from faster_whisper import WhisperModel
model=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=3)
totals=defaultdict(Counter)
for p,h in clips():
 for label,filters in [('base',[]),('denoise',['-af','afftdn=nr=10:nf=-35'])]:
  a=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-nostdin','-protocol_whitelist','file','-f','mov','-i',str(p),'-map','0:a:0',*filters,'-ac','1','-ar','16000','-f','f32le','-'],timeout=90),dtype='float32').copy()
  segs=list(model.transcribe(a,language='tr',word_timestamps=True,vad_filter=False,no_speech_threshold=None,condition_on_previous_text=False,beam_size=3)[0])
  words=[(w.word,w.start,w.end) for s in segs for w in s.words or []]
  cnt=Counter()
  for n,kind,start,end,score in events(words,h):
   pos={'lider':1,'liderligi_aldi':1,'ikinci':2}.get(kind)
   if not pos or not score:continue
   vals=[v for t,v in h[n]['saniye_sira'].items() if int(start)<=int(t)<=int(end)]
   cnt['events']+=1
   if vals:cnt['match' if pos in vals else 'miss']+=1
  print('ALIGN',p.stem,label,len(words),cnt)
  totals[label].update(cnt)
print('TOTAL',dict(totals))
