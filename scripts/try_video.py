from pathlib import Path
import json,random
import numpy as np
from video_ses import norm,identify
from video_iz import overlap,camera
from rapidfuzz.distance import DamerauLevenshtein as DL
from collections import Counter
random.seed(4)
c=Counter()
for file in sorted(Path('veri/video_analiz').glob('2026*_*.json'))[::15]:
    r=json.loads(file.read_bytes())
    roster={int(a['NO']):a for a in r['atlar'] if str(a.get('NO')).isdigit()}
    for n,a in roster.items():
        name=norm(a['AD']).replace(' ','')
        if len(name)<5:continue
        i=random.randint(0,len(name)-2)
        for token in (name,name[:i]+name[i+1:],name[:i]+name[i+1]+name[i]+name[i+2:]):
            old=identify([token],roster)
            scores=sorted([(DL.normalized_similarity(token,norm(x['AD']).replace(' ','')),j) for j,x in roster.items()],reverse=True)
            new=old
            if not old and len(scores)>1 and scores[0][0]>=.8 and scores[0][0]-scores[1][0]>=.2:new=(scores[0][1],)
            c['names']+=1
            for key,p in [('old',old),('new',new)]:
                if p:c[key+('hit' if p[0]==n else 'bad')]+=1
    tracks=(r.get('hareket') or {}).get('izler',{})
    frames={}
    for j,log in tracks.items():
        for e in log:frames.setdefault(e[0],{})[j]=np.array(e[1:5],float)
    for t,frame in frames.items():
        before=frames.get(t-.25,{})
        prev=frames.get(t-.5,{})
        for j,box in frame.items():
            if j not in before or j not in prev or len(frame)<2:continue
            a=before[j];v=a-prev[j]
            c['tracks']+=1
            for key,b in [('still',a),('motion',a+.5*v)]:
                scores=sorted([(overlap(b,q),i) for i,q in frame.items()],reverse=True)
                if scores[0][0]>=.32 and scores[0][0]-scores[1][0]>=.1:c[key+('hit' if scores[0][1]==j else 'bad')]+=1
                c[key+'iou']+=overlap(b,box)
print('RESULT names',[(k,c[k]) for k in ['names','oldhit','oldbad','newhit','newbad']])
print('RESULT tracks',[(k,round(c[k],2)) for k in ['tracks','stillhit','stillbad','motionhit','motionbad','stilliou','motioniou']])
rng=np.random.default_rng(14)
for i in range(100):
    a=rng.integers(0,256,(374,864),dtype='uint8')
    for k,b in [('pan',np.roll(a,3,axis=1)),('cut',rng.integers(0,256,a.shape,dtype='uint8'))]:
        m=camera(a,b,[])
        c[k]+=int(m is not None)
print('RESULT scene',c['pan'],c['cut'])
s=[json.loads(p.read_bytes()) for p in Path('veri/video_ses').glob('2026*_*.json')]
print('RESULT speech',len(s),sum('anlatim' in x for x in s),sum(bool(x.get('olaylar')) for x in s))
