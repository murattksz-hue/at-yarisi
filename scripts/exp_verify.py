import json,collections
from pathlib import Path
from video_ses22 import report
n=raw=after=changed=0
for p in Path('veri/video_ses').glob('20*_*.json'):
 s=json.loads(p.read_bytes())
 video=json.loads((Path('veri/video_analiz')/p.name).read_bytes())
 r=report(p.stem,video,s,{})
 assert not r['tam_analiz'] and len(r['gruplar'])==22
 assert [x['anons'] for x in r['olaylar']]==s['olaylar']
 old=len(s['olaylar'])
 new=sum(r['ozet'].values())
 ids=[]
 for g in r['gruplar'].values():
  assert len(g['ses_olaylari'])==len(set(g['ses_olaylari']))
  for i in g['ses_olaylari']:assert r['olaylar'][i-1]['id']==i
 for o in r['olaylar']:
  if 'ham_anons_idleri' in o:ids.extend(o['ham_anons_idleri'])
 assert len(ids)==len(set(ids))==2*(old-new)
 n+=1;raw+=old;after+=new;changed+=old!=new
print('RESULT verified',n,raw,after,changed)
