from replay_rating import *
import numpy as np,json
from sklearn.ensemble import IsolationForest
V=Path('veri')
read=lambda p:json.loads(p.read_bytes())
def unit(x):
    x=np.asarray(x,float)
    return x/x.sum()
def grade(p,y):
    order=np.argsort(-p,kind='stable')
    return np.array([int(order[0]==y),int(y in order[:3]),-np.log(max(p[y],1e-10))])
def blend(p,q,w):return (1-w)*p+w*q
def scores(records,fn):
    s=np.array([grade(fn(p,x),y) for p,x,y in records])
    return [len(s),*s.sum(0).round(4).tolist()]
def best(rows,j):
    return max([i/20 for i in range(11)],key=lambda w: (lambda s:s[2]+.1*s[1]-.05*s[3])(scores(rows,lambda p,x:blend(p,x[j],w))))
import ast,math,sys
for file in ('analiz3','tahmin_10dk'):
    src=Path('scripts/'+file+'.py').read_text()
    nodes=[e for e in ast.parse(src).body if isinstance(e,ast.FunctionDef) and e.name in ['agfsiz_guc','piyasa_hareketi','yukle','f','gecmis_guc']]
    from functools import lru_cache
    __file__='scripts/analiz3.py'
    exec(compile(ast.Module(body=nodes,type_ignores=[]),'<test>','exec'))
assert gecmis_guc('2026-01-01')=={}
train,test=defaultdict(list),defaultdict(list)
R={};G={}
for day,groups in history():
    if day>='2026-11-26':
        ds=train if day<'2026-12-15' else test
        res=V/'denetim/sonuc'/(day+'.json')
        winners=read(res) if res.exists() else {}
        for path in sorted((V/'tahminler').glob(day+'_*json')):
            hip=path.stem[11:].removesuffix('_agfsiz')
            for r in read(path):
                key=hip+'|'+str(r['kosu'])
                h=r['atlar'];names=[a['ad'] for a in h]
                finish={k:v for k,v in winners.get(key,{}).items() if v[0]!='Koşmaz'}
                win=[k for k,v in finish.items() if v[0]==1]
                if len(win)!=1 or set(names)!=set(finish) or len(names)!=len(finish):continue
                p=unit([a['p'] for a in h]);y=names.index(win[0])
                if path.stem.endswith('_agfsiz'):
                    t=unit(np.exp([(R[n].mu-25)/8 if n in R else 0 for n in names]))
                    g=unit(np.exp([(G[n][0]-1500)/180 if n in G else 0 for n in names]))
                    assert np.allclose(agfsiz_guc(p,names,{n:(R[n].mu-25)/8 for n in names if n in R}),blend(p,t,.5)) or not any(n in R for n in names)
                    ds['rating'].append((p,[t,g],y))
                elif r['model']=='agfli':
                    q=unit([a['agf'] for a in h])
                    ds['morning'].append((p,[q],y))
        path=V/'tahminler_10dk'/(day+'.json')
        if path.exists():
            for key,r in read(path)['kosular'].items():
                if r['olusturma_tr'][:10]!=day or r['olusturma_tr'][11:16]>=r['saat'].replace('.',':').zfill(5):continue
                h=r['atlar'];names=[a['ad'] for a in h]
                win=[k for k,v in winners.get(key,{}).items() if v[0]==1]
                if len(win)!=1 or win[0] not in names:continue
                p=unit([a['p_birlesik10'] for a in h])
                cols=[unit([a[k] for a in h]) if all(a.get(k)!=None for a in h) else p for k in ['p_piyasa10','p_v9_agfli','p_v9_agfsiz']]
                ds['hill'].append((p,cols,names.index(win[0])))
                if r['piyasa_kaynak']!='AGF':continue
                hip,no=key.split('|');vals=[]
                for snap in sorted((V/'agf_kayit'/day).glob(hip+'_????UTC_ebayi.json')):
                    if snap.name[len(hip)+1:len(hip)+5]>r['goruntu_utc']:continue
                    d=read(snap).get(no) or {}
                    if not all(n in d for n in names):continue
                    v=[np.mean([float(x) for x in d[n][:2] if x and float(x)>0] or [0]) for n in names]
                    if min(v)>0:vals.append(unit(v))
                if len(vals)<3:continue
                a=np.log(np.array(vals))
                change=a[-1]-np.mean(a[:-1],0)
                splits=np.arange(1,len(a))[:,None]
                delta=a.mean(0)*splits-np.cumsum(a,axis=0)[:-1]
                change_at=1+np.argmax(np.abs(delta),axis=0)
                step=np.clip([a[t:,i].mean()-a[:t,i].mean() for i,t in enumerate(change_at)],-1,1)
                ds['cusum'].append((p,[unit(p*np.exp(step))],names.index(win[0])))
                features=np.stack([change,a[-1]-a[-2],a.std(0)],axis=1)
                paths=[s for s in sorted((V/'agf_kayit'/day).glob(hip+'_????UTC_ebayi.json')) if s.name[len(hip)+1:len(hip)+5]<=r['goruntu_utc']]
                adj=piyasa_hareketi(p,paths,no,names)
                assert np.allclose(adj,blend(p,unit(p*np.exp(np.clip(change,-1,1))),.5))
                ds['combo'].append((p,[adj,blend(adj,cols[0],.1),blend(adj,cols[1],.1)],names.index(win[0])))
                ds['market'].append((p,features,names.index(win[0])))
    update(day,groups,R,G)
for i in range(3):print('RESULT combined',i,scores(test['combo'],lambda p,x:x[i]))
for k in ['rating','market','cusum']:
    tr,te=train[k],test[k]
    print('RESULT',k,len(tr),scores(te,lambda p,x:p))
    if not tr or not te:continue
    if k=='market':
        iso=IsolationForest(random_state=51).fit(np.vstack([x for p,x,y in tr]))
        for ds in (tr,te):
            for i,(p,x,y) in enumerate(ds):
                step=np.clip(x[:,0],-1,1)
                flag=iso.predict(x)<0
                ds[i]=(p,[unit(p*np.exp(s*step*f)) for f in (1,flag) for s in (-1,1)],y)
    for j in range(len(tr[0][1])):
        w=best(tr,j)
        print('RESULT',k,j,w,scores(te,lambda p,x:blend(p,x[j],w)),scores(te,lambda p,x:blend(p,x[j],.1)))
    if k=='hill':
        path=[]
        for i in range(8):
            j=max(range(3),key=lambda j:scores(tr,lambda p,x:blend(p,x[j],.1))[2])
            if scores(tr,lambda p,x:blend(p,x[j],.1))[2]<=scores(tr,lambda p,x:p)[2]:break
            path.append(j)
            for ds in (tr,te):ds[:]=[(blend(p,x[j],.1),x,y) for p,x,y in ds]
        print('RESULT greedy',path,scores(te,lambda p,x:p))
