import json,glob,collections,itertools
from pathlib import Path
from video_ses22 import compare
from video_esle import match
C=collections.Counter()
for p in Path('veri/video_ses').glob('20*_*.json'):
 s=json.loads(p.read_bytes())
 v=Path('veri/video_analiz')/p.name
 video=json.loads(v.read_bytes()) if v.exists() else {}
 runners=video.get('atlar',[])
 C['speech']+=1
 C['common']+=bool(runners)
 ev=s.get('olaylar',[])
 C['events']+=len(ev)
 for e in ev:
  C['pass'+str(e.get('cozum'))]+=1
  st,tr=compare(e,runners)
  if st.startswith('sıra uyumlu'):
   C['matches']+=1
   if match(p.stem,video,{'olaylar':[e]})[1]['conflict']:C['bad']+=1
 for a,b in itertools.combinations(ev,2):
  if not all(a.get(k)==b.get(k) for k in ['no','at_adayi','olay']):continue
  if a==b:C['identical']+=1
  if not (a.get('iki_cozumde') and b.get('iki_cozumde') and a.get('cozum')!=b.get('cozum')):continue
  x,y=a['anons_baslangic'],a['anons_bitis']
  u,w=b['anons_baslangic'],b['anons_bitis']
  if x==u and y==w:C['same']+=1
  if min(y,w)-max(x,u)>=.8*(max(w,y)-min(x,u)):C['overlap']+=1
print('RESULT',dict(C))
