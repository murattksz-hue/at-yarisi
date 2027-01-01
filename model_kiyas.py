import os,json,sys,math
from pathlib import Path
from collections import defaultdict
import numpy as np
from video_sonuc import norm,winner
task=os.environ['TASK']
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
        rows.append((day,city,names,h,names.index(norm(w['ad'])),[names.index(n) for n in picks],key))
assert len({r[-1] for r in rows})==len(rows)
D=np.array([int(r[0]) for r in rows])
tr=D<20261215
te=~tr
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
if task=='optuna':
    import optuna
    optuna.logging.set_verbosity(optuna.logging.WARNING)
    def opt(t):
        w=np.array([t.suggest_float(str(i),-.25,.5) for i in range(4)])
        q=score(P+X@w)[tr].mean(0)
        return q[1]+.25*q[0]-.15*q[2]-.015*w@w
    study=optuna.create_study(direction='maximize',sampler=optuna.samplers.TPESampler(seed=123))
    study.enqueue_trial({str(i):0. for i in range(4)})
    study.optimize(opt,n_trials=100)
    print('WEIGHTS',study.best_params)
    Z=P+X@np.array([study.best_params[str(i)] for i in range(4)])
elif task=='pymc':
    import pymc as pm
    import pytensor.tensor as pt
    cities,C=np.unique([r[1] for r in rows],return_inverse=True)
    with pm.Model():
        mu=pm.Normal('mu',0,.18)
        scale=pm.HalfNormal('scale',.15)
        offset=pm.Normal('offset',0,1,shape=len(cities))
        w=pm.Deterministic('weights',mu+offset*scale)
        b=pm.Normal('market',0,.25)
        logits=P[tr]*pt.exp(w[C[tr],None])+b*X[tr,:,0]
        pm.Categorical('y',logit_p=logits,observed=Y[tr])
        fit=pm.fit(12000,method='advi',random_seed=42,progressbar=False)
        samp=fit.sample(1000,random_seed=42)
        W=samp.posterior.weights.values.reshape(-1,len(cities)).mean(0)
        Z=P*np.exp(W[C,None])+float(samp.posterior.market.mean())*X[:,:,0]
elif task=='aeon':
    from aeon.distances import dtw_distance
    from scipy.optimize import minimize
    hist=defaultdict(list)
    for path in sorted(root.glob('2026*_*.json')):
        for h in read(path).get('atlar',[]):
            a=sorted((int(k),float(v)) for k,v in h.get('saniye_sira',{}).items() if v)
            if len(a)<20:continue
            t,y=zip(*a)
            if len(t)<.65*(t[-1]-t[0]+1):continue
            hist[norm(h['AD'])].append((path.name[:8],np.interp(np.linspace(t[0],t[-1],16),t,y)))
    templates=[np.ones(16),np.linspace(8,1,16),np.linspace(1,8,16)]
    F=np.zeros((n,m,4))
    for i,(day,city,names,*_) in enumerate(rows):
        for j,name in enumerate(names):
            past=[y for d,y in hist[name] if d<day][-3:]
            if not past:continue
            F[i,j]=[1]+[np.mean([np.exp(-dtw_distance(y,u,window=.15)/100) for y in past]) for u in templates]
    print('HISTORY',F[te,:,0].sum(),sum(len(r[2]) for r in rows if int(r[0])>=20261215))
    fit=minimize(lambda w:logloss(P+F@w)[tr].sum()+5*w@w,np.zeros(4))
    Z=P+F@fit.x
elif task=='monitor':
    import pandas as pd
    from evidently import Report
    from evidently.presets import DataDriftPreset
    data=pd.DataFrame({'favorite':np.exp(P.max(1)),'runners':(P>-90).sum(1).astype(float),'market':np.exp((P+X[:,:,0]).max(1))})
    for shift in (0,.4):
        test=data[te].copy()
        test['favorite']+=shift
        res=Report([DataDriftPreset()]).run(reference_data=data[tr],current_data=test)
        print('DRIFT',shift,[(x['metric_name'],x['value']) for x in res.dict()['metrics']][:5])
    sys.exit()
elif task=='mlflow':
    import mlflow
    mlflow.set_tracking_uri('sqlite:///'+os.environ['RUNNER_TEMP']+'/test.db')
    mlflow.set_experiment('pilot')
    for label,pred in [('model',old),('market',score(P+X[:,:,0]))]:
        with mlflow.start_run(run_name=label) as run:
            mlflow.log_param('cut',20261215)
            mlflow.log_param('sha',os.environ['GITHUB_SHA'])
            mlflow.log_metrics(dict(zip(['first','top3','loss'],pred[te].mean(0))))
        print('READBACK',label,mlflow.get_run(run.info.run_id).data.metrics)
    sys.exit()
new=score(Z)
print('RESULT',task,new[te].mean(0),new[te].sum(0))
diff=new-old
days=np.unique(D[te])
g=np.array([diff[D==d].sum(0) for d in days])
idx=np.random.default_rng(4).integers(len(days),size=(10000,len(days)))
print('CI95 day bootstrap counts',np.percentile(g[idx].sum(1),[2.5,97.5],axis=0))
for mask in (te&(D<20261223),te&(D>=20261223)):
    print('SPLIT',sum(mask),diff[mask].sum(0))
