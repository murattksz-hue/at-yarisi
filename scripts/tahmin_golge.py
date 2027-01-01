"""Paired retrospective check only. No prediction files or model settings written."""
import os,json,math
from pathlib import Path
import numpy as np
from video_sonuc import norm,winner
task=os.environ['TASK']
root=Path('veri/video_analiz')
read=lambda p:json.loads(p.read_bytes())
rows=[]
for path in sorted(Path('veri/tahminler_10dk').glob('20??-??-??.json')):
    day=path.stem.replace('-','')
    if day<'20261126':continue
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
te=(D>=20261215)&(D<=20261231)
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

# Frozen using pre-15 December 2026 data, never refit during reporting.
weights=np.array([.41693783840939647,-.10655925996575794,-.040656914557939426,-.2150272570230127])
candidate=score(P+X@weights)
periods={'test_20261215_31':te,'forward_20270102':D>=20270102}

def note(line):
    print(line,flush=True)
    with open(os.environ['GITHUB_STEP_SUMMARY'],'a',encoding='utf8') as fp:
        print(line+'\n',file=fp)

note('Yalnız yarış öncesi kaydı ve TJK kazananı eşleşen koşular. Canlı seçim değişmez.')
if task=='metrics':
    import mlflow
    mlflow.set_tracking_uri('sqlite:///'+os.environ['RUNNER_TEMP']+'/metrics.db')
    mlflow.set_experiment('AtAnaliz')
    for period,mask in periods.items():
        size=int(mask.sum())
        note(f'### {period} · {size} koşu')
        if not size:continue
        for label,pred in [('Mevcut',old),('Optuna',candidate)]:
            a,b,c=pred[mask].mean(0)
            metrics=dict(first=float(a),top3=float(b),loss=float(c),count=size)
            with mlflow.start_run(run_name=label) as run:
                mlflow.log_params(dict(period=period,sha=os.environ['GITHUB_SHA'],variant=label))
                mlflow.log_metrics(metrics)
            saved=mlflow.get_run(run.info.run_id).data.metrics
            assert all(abs(saved[k]-v)<1e-9 for k,v in metrics.items())
            note(f'{label} · ilk 1 {a:.2%} · ilk 3 {b:.2%} · log kaybı {c:.5f}')
        gains=candidate[mask,1]-old[mask,1]
        note(f'İlk üçte kazanılan {sum(gains>0)}, kaybedilen {sum(gains<0)} koşu.')
        if period.startswith('test'):
            note('Daha önce incelenmiş dönem. Bağımsız ileri test sayılmaz.')

elif task=='drift':
    import pandas as pd
    from evidently import Report
    from evidently.presets import DataDriftPreset
    data=pd.DataFrame({'favorite':np.exp(P.max(1)),'runners':(P>-90).sum(1).astype(float),'market':np.exp((P+X[:,:,0]).max(1))})
    def measure(test):
        res=Report([DataDriftPreset()]).run(reference_data=data[tr],current_data=test)
        return res.dict()['metrics']
    for period,mask in periods.items():
        if mask.sum()<50:
            note(f'{period} · 50 koşudan az, dağılım kontrolü yapılmadı.')
            continue
        drift=measure(data[mask])
        print('DRIFT',str(drift)[:1600])
        note(f'### {period} · {mask.sum()} koşu · referans {tr.sum()} koşu')
        for x in drift:
            name=x.get('metric_name') or x.get('config',{}).get('type') or x.get('id')
            note(f"{name} · {x.get('config',{}).get('column','')} · {x['value']}")
    if os.getenv('CHECK_DRIFT'):
        for shift in (0,.4):
            test=data[tr].copy()
            test['favorite']+=shift
            print('CONTROL',shift,str(measure(test))[:1500])
