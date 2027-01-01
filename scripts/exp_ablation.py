"""Yalnız geçmiş görüntü hareketleri ve spiker olayları."""
import numpy as np
from kismi22 import COLUMNS, EVENTS, WIDTH

KEYS = ['erken','son','lider_sn','sira_artis','sira_kayip','viraj_sira','son_kazanc','trafik_kaybi','lider','ikinci','atak','fark_acti','geride']
INDEX = [[name for _,name in COLUMNS].index(k) if k not in EVENTS else len(COLUMNS)+EVENTS.index(k) for k in KEYS]


def signals(block):
    x = block[:, -WIDTH:][:, INDEX].astype(float)
    if not (np.isfinite(x[:, :8]).any() and np.isfinite(x[:, 8:]).any()):
        return None
    x[:, 8:] = np.log1p(np.nan_to_num(x[:, 8:]))
    mask = np.isfinite(x)
    avg = np.nansum(x, axis=0) / np.maximum(mask.sum(axis=0), 1)
    diff = np.where(mask, x-avg, 0)
    z = diff / np.maximum(diff.std(axis=0), 0.1)
    return z if np.any(z) else None

from arsiv_egit import history,V
from kismi22 import History
from collections import defaultdict
from datetime import date
hist=History(V)
data=[]
for day,rows in history():
 hist.advance(day)
 hist.remember(rows)
 g=defaultdict(list)
 for r in rows:g[r['hip'],r['kosu']].append(r)
 for rs in g.values():
  if len(rs)<=3 or sum(a['sonuc']=='1' for a in rs)!=1 or len({a['kod'] for a in rs})!=len(rs):continue
  rs.sort(key=lambda a:a['kod'])
  z=signals(hist.block(rs,date.fromisoformat(day).toordinal()))
  if z is not None:data.append((day,z,next(i for i,a in enumerate(rs) if a['sonuc']=='1')))

cut=sorted(set(d for d,_,_ in data))
cut=cut[int(.75*len(cut))]
def pack(rows):
    q=np.zeros((len(rows),max(len(z) for _,z,_ in rows),len(KEYS)))
    mask=np.full(q.shape[:2],-1e8)
    for i,(_,z,y) in enumerate(rows):
        q[i,:len(z)]=z
        mask[i,:len(z)]=0
    return q,mask,np.array([y for _,_,y in rows])
tr=pack([r for r in data if r[0]<cut])
te=pack([r for r in data if r[0]>=cut])
def measure(w,ds):
    q,mask,y=ds
    s=q@w+mask
    rank=np.argsort(-s,axis=1,kind='stable')
    return np.mean(rank[:,0]==y),np.mean((rank[:,:3]==y[:,None]).any(1)),np.mean(np.log(np.exp(s).sum(1))-s[np.arange(len(y)),y])
base=np.array([-1,-1,1,1,-1,-1,1,0,1,1,1,1,-1])*.1

from scipy.optimize import minimize
for lo,hi in [(0,8),(8,13),(0,13)]:
 def weight(x):
  w=np.zeros(13)
  w[lo:hi]=x
  return w
 w=weight(minimize(lambda x:measure(weight(x),tr)[2]+.01*x@x,np.zeros(hi-lo)).x)
 print('RESULT',cut,len(te[2]),lo,hi,measure(w,te),w.round(4).tolist())
