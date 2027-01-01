from video_puan import *
from arsiv_egit import build
import optuna
x, rows, _ = build()
data=[]
i=0
for day,hip,no,f,y,odd,names in rows:
    n=len(names)
    z=signals(x[i:i+n])
    i+=n
    if z is not None and n>3:
        data.append((day,z,y))
print('TOTAL',len(data),data[0][0],data[-1][0])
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
def objective(t):
    w=np.array([t.suggest_float(k,-.5,.5) for k in KEYS])
    a,b,c=measure(w,tr)
    return b+.25*a-.2*c-.02*w@w
optuna.logging.set_verbosity(optuna.logging.WARNING)
study=optuna.create_study(direction='maximize',sampler=optuna.samplers.TPESampler(seed=51))
study.enqueue_trial(dict(zip(KEYS,base.tolist())))
study.optimize(objective,n_trials=100)
w=list(study.best_params.values())
print('WEIGHTS',w)
print('RESULT',cut,len(te[2]),list(map(float,measure(base,te))),list(map(float,measure(w,te))))
