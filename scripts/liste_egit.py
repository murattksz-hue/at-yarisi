"""Liste doğrudan eğitimi ve zaman içi kararlılık testi (2.12, kullanıcı: "ikisini de yap").
Kullanım: DUMP=<x.npz> python3 -I scripts/carpan_egit.py  (özellik matrisini yazar), sonra  python3 scripts/liste_egit.py <x.npz>  -> veri/liste_egit.md
1) Liste: ölçü "kazanan listenin ilk K'sında mı" (K: piyasa riskine göre 3/4/5, düşük 9+ at 4, yüksek 12–14 at 6, 15+ at 7; risk = piyasa ölçüsü ps, v2 geçmişte yok). Karşılaştırma: piyasa, mevcut canlı model (28 özellik koşullu logit), LightGBM sıralayıcı (lambdarank / rank_xendcg; hedef doğrudan listede olma). Eğitim 2022–24, sınama 2025–26. Sıra = 1 + kesin büyük sayısı (eşitlik kuralı).
2) Kararlılık: yıl yıl ayrı eğitilmiş ağırlıkların birbirine benzerliği; ileri yürüyen sınama (sabit 2022–23 ağırlıkları, genişleyen pencere, son 1 yıl) 2024, 2025, 2026'da.
Yalnızca okur, veri/liste_egit.md yazar."""
import sys,os,math
import numpy as np
K0=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Z=np.load(sys.argv[1],allow_pickle=True); X=Z['X'];LP=Z['LP'];Y=Z['Y'];RID=Z['RID'];DT=Z['DT'];NAMES=[str(n) for n in Z['NAMES']]
cols=[i for i,n in enumerate(NAMES) if n!='jokeyat_cont']; X=X[:,cols]; NM=[NAMES[i] for i in cols]
ofs=np.r_[0,np.where(np.diff(RID)!=0)[0]+1]; nr=np.diff(np.r_[ofs,len(RID)]); R=len(ofs)
yil=np.array([int(d[:4]) for d in DT[ofs]])          # koşu yılı
p=np.exp(LP); ps=np.add.reduceat(np.where(p<.10,p,0.0),ofs)   # piyasada %10 altı atların toplam olasılık payı (tahmin_10dk.py ile aynı)
risk=np.where(ps<=0.198,0,np.where(ps<=0.31,1,2))       # 0 düşük 1 orta 2 yüksek
Kk=np.where(risk==0,3,np.where(risk==1,4,5)); Kk=np.where((risk==0)&(nr>=9),4,Kk); Kk=np.where(risk==2,np.where(nr>=15,7,np.where(nr>=12,6,5)),Kk); Kk=np.minimum(Kk,nr)
rid_of=np.repeat(np.arange(R),nr)
def fit(mask_r,lam=1.0,it=30):   # koşu maskesi; koşullu logit, piyasa sabit
    m=mask_r[rid_of]; idx=np.where(m)[0]; r=rid_of[idx]; o=np.r_[0,np.where(np.diff(r)!=0)[0]+1]; n=np.diff(np.r_[o,len(idx)])
    Xm=X[idx]; lp=LP[idx]; y=Y[idx]; b=np.zeros(Xm.shape[1]); pen=np.full(len(b),lam)
    for _ in range(it):
        s=lp+Xm@b; mx=np.maximum.reduceat(s,o); e=np.exp(s-np.repeat(mx,n)); z=np.add.reduceat(e,o); q=e/np.repeat(z,n)
        ex=np.add.reduceat(Xm*q[:,None],o); g=(Xm*y[:,None]).sum(0)-ex.sum(0)-pen*b
        A=(Xm*q[:,None]).T@Xm-ex.T@ex+np.diag(pen); d=np.linalg.solve(A,g); b=b+d
        if np.abs(d).max()<1e-8: break
    return b
def skor(b): return LP+X@b
def kayip_r(s,mask_r):   # koşu başına log-kayıp
    mx=np.maximum.reduceat(s,ofs); z=np.add.reduceat(np.exp(s-np.repeat(mx,nr)),ofs); sw=np.add.reduceat(s*Y,ofs)
    return (np.log(z)+mx-sw)[mask_r]
def kazanan_sira(s):    # kazananın sırası = 1 + kesin büyük sayısı
    sw=np.add.reduceat(s*Y,ofs)
    return 1+np.add.reduceat((s>np.repeat(sw,nr)).astype(int),ofs)
tr=yil<=2024; te=yil>=2025
OUT=['# Liste doğrudan eğitimi ve zaman içi kararlılık','']
sp=lambda d:f'{100*d.mean():+.1f} ± {100*d.std(ddof=1)/math.sqrt(len(d)):.1f}'
# ---- 1) liste
b0=fit(tr)
S={'Piyasa':LP.copy(),'Mevcut canlı (28 özellik logit)':skor(b0)}
import lightgbm as lgb
F=np.c_[LP,X,np.repeat(nr,nr),np.repeat(ps,nr)]
for obj in ('lambdarank','rank_xendcg'):
    m=tr[rid_of]; idx=np.where(m)[0]
    ds=lgb.Dataset(F[idx],label=Y[idx],group=nr[tr])
    prm=dict(objective=obj,learning_rate=0.03,num_leaves=15,min_data_in_leaf=300,feature_fraction=0.8,bagging_fraction=0.8,bagging_freq=1,lambda_l2=10,verbose=-1,seed=7,eval_at=[3,5],lambdarank_truncation_level=10)
    bst=lgb.train(prm,ds,num_boost_round=300)
    S[f'LightGBM {obj}']=bst.predict(F)
sira={k:kazanan_sira(v) for k,v in S.items()}
OUT+=['## 1) Listeyi doğrudan eğitmek (sınama 2025–26)','',f'Sınama {int(te.sum()):,} koşu. Risk sınıfı piyasa ölçüsünden (v2 geçmiş için yok); K riske/at sayısına göre. Hücre: kazanan listede olan koşu yüzdesi. Son sütun: mevcut canlı modele göre fark (puan, ± eşleşmiş SE).','',
 '| Model | Dinamik K | K=3 | K=5 | Düşük risk | Orta risk | Yüksek risk | Farkı (dinamik K) |','|---|---|---|---|---|---|---|---|']
ref=(sira['Mevcut canlı (28 özellik logit)']<=Kk)[te].astype(float)
for k,v in sira.items():
    h=(v<=Kk)[te].astype(float); r=risk[te]
    sat=[f'{100*h.mean():.1f}',f'{100*(v<=3)[te].mean():.1f}',f'{100*(v<=5)[te].mean():.1f}']+[f'{100*h[r==c].mean():.1f}' for c in (0,1,2)]
    OUT.append(f'| {k} | '+' | '.join(sat)+f" | {'-' if k.startswith('Mevcut') else sp(h-ref)} |")
ort=Kk[te].mean(); OUT+=['',f'Ortalama liste uzunluğu (sınama): {ort:.2f} at. Koşu sayısı: düşük {int((risk[te]==0).sum())}, orta {int((risk[te]==1).sum())}, yüksek {int((risk[te]==2).sum())}.']
# ---- 2) kararlılık
OUT+=['','## 2) Zaman içi kararlılık','','### Yıl yıl ayrı eğitilmiş ağırlıklar (28 özellik)','']
yl=[y for y in (2022,2023,2024,2025,2026) if (yil==y).sum()>1000]; B={y:fit(yil==y) for y in yl}
OUT+=['| Yıl çifti | Ağırlık vektörü korelasyonu |','|---|---|']
for i,a in enumerate(yl):
    for c in yl[i+1:]: OUT.append(f'| {a} – {c} | {np.corrcoef(B[a],B[c])[0,1]:+.2f} |')
OUT+=['','Anahtar özellikler (b, yıla göre): '+', '.join(NM[j] for j in range(len(NM)) if NM[j] in ('jk_cont','ant_cont','sahip_cont','at_cont','hp_z','kulvar_no','jup')),'']
OUT+=['| Özellik | '+' | '.join(map(str,yl))+' |','|---|'+'---|'*len(yl)]
for j,n in enumerate(NM):
    if n in ('jk_cont','ant_cont','sahip_cont','at_cont','hp_z','hp_rank','kilo_fark','kulvar_no','jup','kgs_ilk','hs_win30','ms_nodist_long'): OUT.append(f'| {n} | '+' | '.join(f'{B[y][j]:+.2f}' for y in yl)+' |')
OUT+=['','### İleri yürüyen sınama (piyasaya göre log-kayıp farkı ×1000 ve dinamik-K yakalama %)','','| Sınama yılı | Sabit 2022–23 | Genişleyen pencere | Son 1 yıl | Piyasa yakalama % | Sabit | Genişleyen | Son 1 yıl |','|---|---|---|---|---|---|---|---|']
bs=fit((yil>=2022)&(yil<=2023))
for ty in (2024,2025,2026):
    mt=yil==ty
    if mt.sum()<500: continue
    base=kayip_r(LP,mt); hs=[]; cells=[]
    bs_=bs; bg=fit(yil<ty); b1=fit(yil==ty-1)
    for bb in (bs_,bg,b1):
        s=skor(bb); d=1000*(base-kayip_r(s,mt)); cells.append(f'{d.mean():+.2f} ± {d.std(ddof=1)/math.sqrt(len(d)):.2f}'); hs.append(100*(kazanan_sira(s)<=Kk)[mt].mean())
    pm=100*(kazanan_sira(LP)<=Kk)[mt].mean()
    OUT.append(f'| {ty} ({int(mt.sum()):,} koşu) | '+' | '.join(cells)+f' | {pm:.1f} | '+' | '.join(f'{h:.1f}' for h in hs)+' |')
open(os.path.join(K0,'veri','liste_egit.md'),'w',encoding='utf-8').write('\n'.join(OUT)+'\n'); print('\n'.join(OUT))
