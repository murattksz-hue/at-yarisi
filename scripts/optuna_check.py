import os,json,sys,math
from pathlib import Path
from collections import defaultdict
import numpy as np
from video_sonuc import norm,winner
from copy import deepcopy
from model_optuna import uygula,olasilik
races={}
root=Path('veri/video_analiz')
read=lambda p:json.loads(p.read_bytes())
rows=[]
for path in sorted(Path('veri/tahminler_10dk').glob('2026*.json')):
    day=path.stem.replace('-','')
    for a in read(path)['kosular'].values():
        city=norm(a['hip'])
        key=day+'_'+city+'_'+str(a['kosu'])
        p=root/(key+'.json')
        if not p.exists() or not a.get('secim_ilk3'):continue
        if a['olusturma_tr'][:10]!=path.stem or a['olusturma_tr'][11:16]>=a['saat'].replace('.',':').zfill(5):continue
        w=winner(key,read(p))
        if not w or w['kaynak']!='TJK':continue
        h=a['atlar']
        names=[norm(x['ad']) for x in h]
        if len(set(names))!=len(names) or norm(w['ad']) not in names:continue
        picks=list(map(norm,a['secim_ilk3']))
        if len(picks)!=3 or not set(picks)<=set(names):continue
        if not all(x.get('p_birlesik10') for x in h):continue
        races[key]=a
        rows.append((day,city,names,h,names.index(norm(w['ad'])),[names.index(n) for n in picks],key))
assert len({r[-1] for r in rows})==len(rows)
D=np.array([int(r[0]) for r in rows])
tr=D<20261215
te=(~tr)&(D<=20261231)
n=len(rows)
m=max(len(r[2]) for r in rows)
Y=np.array([r[4] for r in rows])
I=np.arange(n)
P=np.full((n,m),-100.)
X=np.zeros((n,m,4))
for i,r in enumerate(rows):
    for j,a in enumerate(r[3]):
        P[i,j]=math.log(a['p_birlesik10'])
        X[i,j]=[math.log(a.get(k) or a['p_birlesik10'])-P[i,j] for k in ('p_piyasa10','p_v9_agfli','p_v9_agfsiz')]+[a.get('h2h') or 0]
def logloss(z):
    return np.log(np.exp(z).sum(1))-z[I,Y]
def score(z,picks=None):
    if picks is None:picks=np.argsort(-z,axis=1,kind='stable')[:,:3]
    return np.column_stack((picks[:,0]==Y,(picks==Y[:,None]).any(1),logloss(z)))
old=score(P,np.array([r[5] for r in rows]))
print('BASE train/test',sum(tr),sum(te),old[te].mean(0),old[te].sum(0),flush=True)

ref=np.argsort(-(P+X@np.array([.41693783840939647,-.10655925996575794,-.040656914557939426,-.2150272570230127])),axis=1,kind='stable')
hits=[]
for i,(day,city,names,h,y,ix,key) in enumerate(rows):
    a=deepcopy(races[key])
    assert uygula(a)
    assert a['optuna_eski']['secim_ilk3']==races[key]['secim_ilk3']
    assert math.isclose(sum(x['p_birlesik10'] for x in a['atlar']),1)
    assert [norm(x) for x in a['secim_ilk3']]==[names[j] for j in ref[i,:3]]
    assert a['secim_1']==a['secim_ilk3'][0]
    assert a['secim_liste']==[names_h['ad'] for names_h in sorted(a['atlar'],key=lambda x:-x['p_birlesik10'])[:a['liste_uzunlugu']]]
    b=deepcopy(a)
    assert not uygula(a) and a==b
    if te[i]:hits.append((norm(a['secim_1'])==names[y],names[y] in map(norm,a['secim_ilk3'])))
for val in [None,0,-1,float('inf')]:
    a=deepcopy(races[key])
    a['atlar'][0]['p_birlesik10']=val
    b=deepcopy(a)
    assert not uygula(a) and a==b
print('RESULT',len(hits),np.sum(hits,axis=0))
assert len(hits)==215 and list(np.sum(hits,axis=0))==[69,138]

morning=[]
for file in Path("veri/tahminler").glob("2026-12-??_*.json"):
    day,city=file.stem.split("_",1)
    if day<'2026-12-15' or '_' in city:continue
    for race in read(file):
        k=day.replace('-','')+'_'+norm(city)+'_'+str(race['kosu'])
        if k not in races or race.get('model')!='agfli':continue
        h=race['atlar']
        names=[norm(x['ad']) for x in h]
        win=norm(winner(k,read(root/(k+'.json')))['ad'])
        if win not in names:continue
        p=[x['p'] for x in h]
        q=[x['agf'] for x in h]
        y=names.index(win)
        assert olasilik(p) is p
        morning.append([int(y in np.argsort(-np.array(z),kind='stable')[:3]) for z in (p,olasilik(p,q))])
print("RESULT morning",len(morning),np.sum(morning,axis=0))
