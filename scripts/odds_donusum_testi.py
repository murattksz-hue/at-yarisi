"""Ganyan → olasılık dönüşümü karşılaştırması (2.12, goto düzeltildi): normalize, güç (p∝(1/g)^k), Shin, goto_conversion fikri (ters oranlardan aynı standart hata birimi kadar çıkar; gotoConversion/goto_conversion MIT, kod kopyalanmadı, yöntem tarifinden sıfırdan yazıldı).
Ölçü: kazananın log-kaybı (koşu başına, düşük = iyi), at_gecmisi 2022+, >=5 at, ganyan tam, tek kazanan. k eğitim 2022–24'te seçilir, sınama 2025–26. Fark ham normalizasyona göre ×1000 ± eşleşmiş SE. Yazar veri/odds_donusum_testi.md."""
import os,glob,gzip,csv,io,math
import numpy as np
K=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def f(v):
    try: return float(str(v).replace(',','.'))
    except Exception: return None
def norm(g): q=1/g; return q/q.sum()
def power(g,k): q=(1/g)**k; return q/q.sum()
def goto(g):
    # repo formülü: SE=sqrt((p-p²)/p)=sqrt(1-p); step=(sum p - 1)/sum SE; çıkış p-SE*step; <=0 çıkarsa çarpımsal normalizasyon
    inv=1/g; se=np.sqrt(1-inv); q=inv-se*(inv.sum()-1)/se.sum()
    if (q<=0).any() or inv.sum()<=1: q=inv
    return q/q.sum()
def shin(g):
    inv=1/g; S=inv.sum()
    def pz(z): return (np.sqrt(z*z+4*(1-z)*inv**2/S)-z)/(2*(1-z))
    lo,hi=0.0,0.4
    for _ in range(60):
        mid=(lo+hi)/2
        if pz(mid).sum()>1: lo=mid
        else: hi=mid
    q=pz((lo+hi)/2); return q/q.sum()
RACES=[]
for fn in sorted(glob.glob(os.path.join(K,'veri','at_gecmisi','*','*.csv.gz'))):
    R={}
    for r in csv.DictReader(io.TextIOWrapper(gzip.open(fn),encoding='utf-8')): R.setdefault((r['tarih'],r['hip'],r['kosu']),[]).append(r)
    for key,rs in R.items():
        if key[0]<'2022-01-01' or len(rs)<5: continue
        g=[f(r['ganyan']) for r in rs]
        if any(x is None or x<=1 for x in g) or sum(r['sonuc'].strip()=='1' for r in rs)!=1: continue
        RACES.append((key[0],np.array(g),[r['sonuc'].strip()=='1' for r in rs].index(True)))
tr=[r for r in RACES if r[0]<'2025-01-01']; te=[r for r in RACES if r[0]>='2025-01-01']
ll=lambda S,fn:np.array([-math.log(max(fn(g)[w],1e-9)) for _,g,w in S])
ks=np.arange(0.90,1.31,0.01); kb=min(ks,key=lambda k:ll(tr,lambda g:power(g,k)).mean())
M={'Ham normalize (1/g)':norm,f'Güç k={kb:.2f} (eğitimde seçildi)':lambda g:power(g,kb),'Güç k=1,05 (şimdiki)':lambda g:power(g,1.05),'Shin':shin,'goto_conversion fikri':goto}
base=ll(te,norm)
O=['# Ganyan → olasılık dönüşümü karşılaştırması','',f'Eğitim 2022–24 {len(tr):,} koşu, sınama 2025–26 {len(te):,} koşu. Ölçü: kazananın log-kaybı (düşük iyi). Fark = ham normalizasyon − yöntem (×1000, pozitif = yöntem daha iyi) ± eşleşmiş SE.','','| Yöntem | Sınama log-kaybı | Farkı (×1000) |','|---|---|---|']
res={}
for ad,fn in M.items():
    L=ll(te,fn); d=1000*(base-L); res[ad]=L
    O.append(f'| {ad} | {L.mean():.4f} | {d.mean():+.2f} ± {d.std(ddof=1)/math.sqrt(len(d)):.2f} |')
a=list(M)[2]; b=list(M)[4]; d=1000*(res[a]-res[b])
O+=['',f'goto_conversion fikri − güç k=1,05: {d.mean():+.2f} ± {d.std(ddof=1)/math.sqrt(len(d)):.2f} (pozitif = goto daha iyi).','']
# yarı yarıya tutarlılık
tar=sorted({r[0] for r in te}); mid=tar[len(tar)//2]; ix=np.array([r[0]<mid for r in te])
O+=['| Yarı | goto − güç(1,05) (×1000) |','|---|---|']
for ad,s in (('2025 ve 2026 ilk yarı',ix),('sonraki yarı',~ix)):
    x=1000*(res[a]-res[b])[s]; O.append(f'| {ad} | {x.mean():+.2f} ± {x.std(ddof=1)/math.sqrt(len(x)):.2f} |')
# kalibrasyon: uzun at (p<%10) A/E
for ad,fn in (('Güç k=1,05',lambda g:power(g,1.05)),('goto_conversion fikri',goto),('Ham',norm)):
    w=e=0
    for _,g,wi in te:
        q=fn(g); m=q<.10; w+=int(m[wi]); e+=q[m].sum()
    O.append(f'\n{ad}: p<%10 atlarda kazanan/beklenen = {w}/{e:.0f} = {w/e:.3f}')
open(os.path.join(K,'veri','odds_donusum_testi.md'),'w',encoding='utf-8').write('\n'.join(O)+'\n'); print('\n'.join(O))
