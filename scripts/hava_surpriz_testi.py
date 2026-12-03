"""Hava ve gözden kaçan kazanan (3.12): hava_gecmis.json kapsamındaki koşu günlerinde ıslaklık/sıcaklık sınıfına göre
gözden kaçan kazanan (ganyan>=10) oranı, piyasanın beklediğiyle (güç k=1,05, p ∝ (1/g)^1,05) karşılaştırılır.
Yazar veri/hava_surpriz_testi.md."""
import os,glob,gzip,csv,io,json,math
import numpy as np
K=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
H=json.load(open(os.path.join(K,'veri','hava_gecmis.json'),encoding='utf-8'))
def f(v):
    try: return float(str(v).replace(',','.'))
    except Exception: return None
kat=lambda i:'kuru' if i<1 else ('hafif' if i<5 else 'ıslak')
sic=lambda t:'soğuk(<12)' if t<12 else ('ılık' if t<28 else 'sıcak(28+)')
R=[]
for fn in sorted(glob.glob(os.path.join(K,'veri','at_gecmisi','*','*.csv.gz'))):
    D={}
    for r in csv.DictReader(io.TextIOWrapper(gzip.open(fn),encoding='utf-8')): D.setdefault((r['tarih'],r['hip'],r['kosu']),[]).append(r)
    for (t,h,k),rs in D.items():
        hv=H.get(f'{t}_{h}')
        if not hv or len(rs)<5: continue
        g=[f(r['ganyan']) for r in rs]
        if any(x is None or x<=1 for x in g) or sum(r['sonuc'].strip()=='1' for r in rs)!=1: continue
        g=np.array(g); q=(1/g)**1.05; q/=q.sum(); w=[r['sonuc'].strip()=='1' for r in rs].index(True)
        m=g>=10
        R.append((t,h,rs[0]['pist'],kat(hv['islaklik']),sic(hv['sicaklik'] or 20),int(m[w]),q[m].sum(),len(rs)))
def tablo(ad,idx):
    O=[f'\n### {ad}','','| Grup | Koşu | Gözden kaçan kazanan | Beklenen | Gerçek/Beklenen | z |','|---|---|---|---|---|---|']
    for key in sorted({r[idx] for r in R}):
        S=[r for r in R if r[idx]==key]
        if len(S)<30: continue
        o=sum(r[5] for r in S); e=sum(r[6] for r in S); v=sum(r[6]*(1-r[6]) for r in S)
        O.append(f'| {key} | {len(S)} | {o} | {e:.1f} | {o/e:.2f} | {(o-e)/math.sqrt(v):+.2f} |')
    return O
o=sum(r[5] for r in R); e=sum(r[6] for r in R)
L=['# Hava ve gözden kaçan kazanan (ganyan ≥10)','',f'Kapsam: hava verisi olan günler ({min(r[0] for r in R)} → {max(r[0] for r in R)}), {len(R)} koşu. Genel: {o} gözden kaçan kazanan, beklenen {e:.1f} (A/E {o/e:.2f}). z = (gerçek−beklenen)/SE, |z|<2 anlamsız.']
L+=tablo('Islaklık (yağış)',3)+tablo('Sıcaklık',4)+tablo('Pist türü',2)
for p in sorted({r[2] for r in R}):
    S=[r for r in R if r[2]==p]
    L+=[f'\n### {p}: ıslaklığa göre','','| Grup | Koşu | Gerçek | Beklenen | A/E | z |','|---|---|---|---|---|---|']
    for key in ('kuru','hafif','ıslak'):
        T=[r for r in S if r[3]==key]
        if len(T)<30: continue
        a=sum(r[5] for r in T); b=sum(r[6] for r in T); v=sum(r[6]*(1-r[6]) for r in T)
        L.append(f'| {key} | {len(T)} | {a} | {b:.1f} | {a/b:.2f} | {(a-b)/math.sqrt(v):+.2f} |')
open(os.path.join(K,'veri','hava_surpriz_testi.md'),'w',encoding='utf-8').write('\n'.join(L)+'\n'); print('\n'.join(L))
