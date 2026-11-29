"""Eğitim testleri 4–8 (29.11, kullanıcı: 'burayı tamamla 8'e kadar'): 4 risk modeli v3, 5 v9 tarzı özelliklerle birleşik logit, 6 liste uzunluğu eğrisi, 7 altılı geriye dönük test, 8 dinlenme süresi (KGS), koşu sırası.
Kullanım: egitim_4_8.py -> veri/egitim_4_8.md. Girdi: carpan_egit.py'nin dizileri (X, LP, Y, RID, DT; EGITIM_CACHE=<npz> verilirse oradan, yoksa carpan_egit içe aktarılır, ~3 dk) + at_gecmisi (kronolojik, sızıntısız). Eğitim 2022–2024, sınama 2025–2026.
Yalnızca okur; yazar veri/egitim_4_8.md."""
import os,sys,glob,gzip,csv,io,math,json,collections,datetime
import numpy as np
K=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,os.path.join(K,'scripts')); import kosu_tipi as KT
CP=os.environ.get('EGITIM_CACHE')
if CP and os.path.exists(CP): Z=np.load(CP,allow_pickle=True); X,LP,Y,RID,DT=Z['X'],Z['LP'],Z['Y'],Z['RID'],Z['DT']
else:
    import carpan_egit as C; X,LP,Y,RID,DT=C.X,C.LP,C.Y,C.RID,C.DT
tr=DT<'2025-01-01'; te=~tr; N=len(Y)
def f(v):
    try: return float(str(v).replace(',','.'))
    except Exception: return None
# ---- koşu düzeyi ve at düzeyi ek özellikler (aynı süzgeç ve sıra: geçerli, >=2022)
R={}
import collections as _c
R=_c.defaultdict(list)
for fn in sorted(glob.glob(os.path.join(K,'veri','at_gecmisi','*','*.csv.gz'))):
    for r in csv.DictReader(io.TextIOWrapper(gzip.open(fn),encoding='utf-8')): R[(r['tarih'],r['hip'],r['kosu'])].append(r)
HIPS=['Adana','Ankara','Antalya','Bursa','Diyarbakır','Elazığ','İstanbul','İzmir','Kocaeli','Şanlıurfa']
AILE=['Şartlı','Handikap','KV','Grup','Satış','Açık','Listed','Maiden (kazanmamışlar)','Diğer']; PIST=['Kum','Çim','Sentetik']
def feat(pp,hp,kl,irk,mesafe,wd,pist,hip,aile,saat):   # kosu_riski_v2.feat ile aynı
    sp=np.sort(pp)[::-1]; hpv=[x for x in hp if x]; klv=[x for x in kl if x]
    return [float(pp[pp<.10].sum()),len(pp),float(sp[0]),float(sp[1]),float(sp[2]),-float(np.sum(pp*np.log(pp))),float(sp[0]-sp[1]),
            float(np.std(hpv)) if len(hpv)>2 else -1,float(max(hpv)-min(hpv)) if len(hpv)>2 else -1,float(np.std(klv)) if len(klv)>2 else -1,float(max(klv)-min(klv)) if len(klv)>2 else -1,
            irk,float(mesafe or 0),wd,PIST.index(pist) if pist in PIST else 3,HIPS.index(hip) if hip in HIPS else -1,AILE.index(aile) if aile in AILE else -1,saat]
LAST={}; KGS=[];HPZ=[];HPR=[];KLF=[];KUL=[];KNO=[];V2F=[];RACE=[]   # at: kgs, hp z, hp sırası yüzdesi, kilo farkı, kulvar, koşu no ; koşu: v2 özellik, bilgi
for key in sorted(R):
    rs=R[key]; g=[f(r['ganyan']) for r in rs]
    gec=len(rs)>=5 and not any(x is None or x<=1 for x in g) and sum(r['sonuc'].strip()=='1' for r in rs)==1
    if gec and key[0]>='2022-01-01':
        d0=datetime.date.fromisoformat(key[0]); sv=sum(1/x for x in g); pp=np.array([1/x/sv for x in g])
        hp=[f(r['hp']) for r in rs]; kl=[f(r['kilo']) for r in rs]; hpv=[x for x in hp if x]; klv=[x for x in kl if x]
        mu=np.mean(hpv) if len(hpv)>2 else None; sd=np.std(hpv) if len(hpv)>2 else None
        for i,r in enumerate(rs):
            l=LAST.get(r['kod']); KGS.append((d0-datetime.date.fromisoformat(l)).days if l else -1)
            HPZ.append(((hp[i]-mu)/10.0 if hp[i] and mu is not None else 0.0)); HPR.append((sum(1 for x in hpv if x>hp[i])/len(hpv) if hp[i] and len(hpv)>2 else 0.5))
            KLF.append(((kl[i]-max(klv))/5.0 if kl[i] and len(klv)>2 else 0.0)); st=f(r['start']); KUL.append(float(st if st else 0)); KNO.append(int(key[2]) if key[2].isdigit() else 0)
        t=KT.tur(rs[0]['tur'] or ''); gr=(rs[0]['grup'] or '').strip(); saat=rs[0]['saat'][:2]
        V2F.append(feat(pp,hp,kl,int(gr.endswith('A')),f(rs[0]['mesafe']),d0.weekday(),(rs[0]['pist'] or '').strip(),key[1],KT.aile(t),float(saat) if saat.isdigit() else -1))
        RACE.append((key[0],key[1],int(key[2]) if key[2].isdigit() else 0,len(rs),KT.aile(t),'Arap' if gr.endswith('A') else 'İng'))
    for r in rs: LAST[r['kod']]=key[0]
KGS=np.array(KGS,float);HPZ=np.array(HPZ);HPR=np.array(HPR);KLF=np.array(KLF);KUL=np.array(KUL);KNO=np.array(KNO,float);V2F=np.array(V2F)
assert len(KGS)==N and len(V2F)==len(set(RID)),(len(KGS),N)
# ---- koşullu logit (carpan_egit ile aynı)
def parca(mask):
    idx=np.where(mask)[0]; r=RID[idx]; ofs=np.r_[0,np.where(np.diff(r)!=0)[0]+1]; return idx,ofs
def fit(Xa,mask,lam=1.0,it=30):
    idx,ofs=parca(mask); Xm=Xa[idx]; lp=LP[idx]; y=Y[idx]; n=np.diff(np.r_[ofs,len(idx)]); b=np.zeros(Xm.shape[1])
    for _ in range(it):
        s=lp+Xm@b; mx=np.maximum.reduceat(s,ofs); e=np.exp(s-np.repeat(mx,n)); z=np.add.reduceat(e,ofs); q=e/np.repeat(z,n)
        ex=np.add.reduceat(Xm*q[:,None],ofs); grad=(Xm*y[:,None]).sum(0)-ex.sum(0)-lam*b
        A=(Xm*q[:,None]).T@Xm; Hs=A-ex.T@ex+lam*np.eye(len(b)); d=np.linalg.solve(Hs,grad); b=b+d
        if np.abs(d).max()<1e-8: break
    return b
def kayip(Xa,b,mask):
    idx,ofs=parca(mask); n=np.diff(np.r_[ofs,len(idx)]); s=LP[idx]+(Xa[idx]@b if b is not None else 0); y=Y[idx]
    mx=np.maximum.reduceat(s,ofs); z=np.add.reduceat(np.exp(s-np.repeat(mx,n)),ofs); return np.log(z)+mx-np.add.reduceat(s*y,ofs)
base=kayip(X,None,te)
def fark(L): d=base-L; return f'{1000*d.mean():+.2f} ± {1000*d.std(ddof=1)/math.sqrt(len(d)):.2f}'
X18=X[:,:18]; b18=fit(X18,tr); L18=kayip(X18,b18,te)
def vs18(Xa,mask_cols=None):
    b=fit(Xa,tr); L=kayip(Xa,b,te); d=L18-L; return fark(L),f'{1000*d.mean():+.2f} ± {1000*d.std(ddof=1)/math.sqrt(len(d)):.2f}',b
OUT=['# Eğitim testleri 4–8','',f'Eğitim 2022–2024, sınama 2025–2026 ({int(te.sum()):,} at). Log-kayıp farkları ×1000, ± eşleşmiş SE; pozitif = daha iyi.','',f'Referans: 18 özellikli eğitilmiş çarpan, piyasaya göre {fark(L18)}.','']
# ---- 8: KGS, koşu sırası, saat
KB=np.c_[(KGS>=0)&(KGS<=14),(KGS>=29)&(KGS<=60),(KGS>=61)&(KGS<=120),KGS>120,KGS<0].astype(float); KN=np.c_[KNO<=2,KNO>=7].astype(float)
OUT+=['## 8) Dinlenme süresi (KGS), koşu sırası','','| Grup | At | Kazanma | A/E |','|---|---|---|---|']
P=np.exp(LP)
for ad,m in (('KGS ≤14 gün',(KGS>=0)&(KGS<=14)),('KGS 15–28',(KGS>=15)&(KGS<=28)),('KGS 29–60',(KGS>=29)&(KGS<=60)),('KGS 61–120',(KGS>=61)&(KGS<=120)),('KGS >120',KGS>120),('ilk koşu (geçmiş yok)',KGS<0),('koşu 1–2',KNO<=2),('koşu 3–6',(KNO>=3)&(KNO<=6)),('koşu 7+',KNO>=7)):
    n=int(m.sum()); w=Y[m].sum(); e=P[m].sum(); OUT.append(f'| {ad} | {n:,} | {int(w):,} | {w/e:.2f} (z {(w-e)/math.sqrt(e):+.1f}) |')
OUT.append('')
Xk=np.c_[X18,KB,KN]; r_,r2,_=vs18(Xk)
OUT+=[f'18 özellik + KGS grupları + koşu sırası: piyasaya göre {r_}, 18 özelliğe göre {r2}.','']
# ---- 5: v9 tarzı özellikler
UL=np.c_[HPZ,HPR,KLF,(KUL>0)&(KUL<=3),KUL/10.0].astype(float)
Xv=np.c_[X18,UL]; r_,r2,_=vs18(Xv)
OUT+=['## 5) v9 tarzı özelliklerle birleşik logit','',"v9'un tam yeniden eğitimi (aygır/kulvar/hava tabloları, program dizinleri) ayrı altyapı gerektirir; burada v9'un özellik ailesinden at_gecmisi'nde olanlar (HP farkı, HP sırası, kilo farkı, iç kulvar, kulvar no) 18 özelliğe eklendi.",'',f'18 + v9 tarzı (HP z, HP sırası, kilo farkı, iç kulvar, kulvar): piyasaya göre {r_}, 18 özelliğe göre {r2}.','']
Xall=np.c_[X18,KB,KN,UL]; r_,r2,_=vs18(Xall)
OUT+=[f'18 + KGS + koşu sırası + v9 tarzı birlikte: piyasaya göre {r_}, 18 özelliğe göre {r2}.','']
# ---- ayarlı olasılıklar (eğitim ağırlıklarıyla) ve koşu sıraları
idxA=np.arange(N); ofsA=np.r_[0,np.where(np.diff(RID)!=0)[0]+1]; nA=np.diff(np.r_[ofsA,N])
sA=LP+X18@b18; mx=np.maximum.reduceat(sA,ofsA); eA=np.exp(sA-np.repeat(mx,nA)); PA=eA/np.repeat(np.add.reduceat(eA,ofsA),nA)
def rank_win(p):
    out=np.zeros(len(ofsA),int)
    for i,(o,n) in enumerate(zip(ofsA,nA)):
        pp=p[o:o+n]; yy=Y[o:o+n]; w=int(np.argmax(yy)); out[i]=1+int((pp>pp[w]).sum())
    return out
RWA=rank_win(PA); RWM=rank_win(P)
race_te=np.array([DT[o]>='2025-01-01' for o in ofsA]); race_tr=~race_te
# ---- 4: risk modeli v3
import lightgbm as lgb
from sklearn.metrics import roc_auc_score
def adjf(o,n):
    pm=P[o:o+n]/P[o:o+n].sum(); pa=PA[o:o+n]; sp=np.sort(pa)[::-1]; spm=np.sort(pm)[::-1]
    lm=np.abs(np.log(pa/pm)); return [float(sp[0]),float(sp[:3].sum()),float(sp[:4].sum()),-float(np.sum(pa*np.log(pa))),float(pa[pa<.10].sum()),float(np.sum(pa*np.log(pa/pm))),float(lm.max()),float((lm>.1).sum()),float(sp[0]-spm[0]),float(sp[:3].sum()-spm[:3].sum())]
ADJ=np.array([adjf(o,n) for o,n in zip(ofsA,nA)]); V=np.c_[V2F,ADJ]
OUT+=['## 4) Risk modeli v3','',"Hedef: kazananın, çarpanlı olasılığa (18 özellik, eğitim ağırlıkları) göre ilk K dışından gelmesi. Özellikler: mevcut v2 özellikleri; v3 ayrıca çarpanlı dağılım özellikleri (ilk at payı, ilk 3 payı, entropi, p<%10 payı, piyasadan KL, en büyük çarpan, belirgin çarpanlı at sayısı). Sınama AUC'si (2025–2026):",'','| Hedef | Piyasa p<%10 payı tek başına | v2 özellikleri | v3 (v2 + çarpanlı dağılım) |','|---|---|---|---|']
mk=lambda:lgb.LGBMClassifier(n_estimators=300,learning_rate=0.03,num_leaves=15,min_child_samples=100,subsample=0.8,colsample_bytree=0.8,verbose=-1)
for Kk in (3,4,5):
    y=(RWA>Kk).astype(int); a0=roc_auc_score(y[race_te],V2F[race_te,0])
    m2=mk().fit(V2F[race_tr],y[race_tr]); a2=roc_auc_score(y[race_te],m2.predict_proba(V2F[race_te])[:,1])
    m3=mk().fit(V[race_tr],y[race_tr]); a3=roc_auc_score(y[race_te],m3.predict_proba(V[race_te])[:,1])
    OUT.append(f'| ilk {Kk} dışı (taban %{100*y[race_te].mean():.0f}) | {a0:.4f} | {a2:.4f} | {a3:.4f} |')
OUT.append('')
# ---- 6: liste uzunluğu eğrisi (sınama yarısı): sınıf = v2 + piyasa riski (canlıdaki kural), kapsama = kazanan ilk K içinde
y3=(RWA>3).astype(int); m3=mk().fit(V2F[race_tr],(RWM>3).astype(int)[race_tr]); pr=m3.predict_proba(V2F)[:,1]; q=np.quantile(pr[race_tr],[1/3,2/3])
sc2=np.where(pr<=q[0],0,np.where(pr<=q[1],1,2)); psv=V2F[:,0]; scp=np.where(psv<=.198,0,np.where(psv<=.31,1,2)); SC=np.maximum(sc2,scp); AD=['düşük','orta','yüksek']
atb=np.array([0 if r[3]<=8 else 1 if r[3]<=11 else 2 if r[3]<=14 else 3 for r in RACE]); ATN=['5-8 at','9-11 at','12-14 at','15+ at']
OUT+=['## 6) Liste uzunluğu eğrisi (sınama, çarpanlı sıralamaya göre)','','Risk sınıfı canlıdaki kural (piyasa ölçüsü ve v2 sınıfından riskli olan). Kapsama = kazananın ilk K içinde olma oranı.','','| Grup | Koşu | K=3 | K=4 | K=5 | K=6 | K=7 | Mevcut kural K |','|---|---|---|---|---|---|---|---|']
def kap(m): 
    n=int(m.sum()); return n,[100*float((RWA[m]<=k).mean()) for k in (3,4,5,6,7)]
for c in range(3):
    n,v=kap(race_te&(SC==c)); OUT.append(f'| {AD[c]} | {n} | '+' | '.join(f'%{x:.0f}' for x in v)+f' | {3+c} (%{v[c]:.0f}) |')
for a in range(4):
    for c in range(3):
        m=race_te&(SC==c)&(atb==a)
        if m.sum()>=150: n,v=kap(m); OUT.append(f'| {AD[c]}, {ATN[a]} | {n} | '+' | '.join(f'%{x:.0f}' for x in v)+f' | {3+c} (%{v[c]:.0f}) |')
OUT.append('')
OUT+=['Hedef kapsama için gereken en küçük K (sınama, sınıf × at sayısı, >=150 koşu):','','| Grup | %75 | %80 | %85 | %90 |','|---|---|---|---|---|']
for a in range(4):
    for c in range(3):
        m=race_te&(SC==c)&(atb==a)
        if m.sum()>=150:
            cell=[]
            for t in (75,80,85,90):
                kk=next((k for k in range(1,16) if 100*float((RWA[m]<=k).mean())>=t),'>15'); cell.append(str(kk))
            OUT.append(f'| {AD[c]}, {ATN[a]} | '+' | '.join(cell)+' |')
OUT.append('')
# ---- 7: altılı geriye dönük test: aynı hipodromda aynı gün art arda 6 koşu (1–6 ve son 6, >=8 koşu varsa)
KR=np.where(SC==0,3,np.where(SC==1,4,5)); DAY=collections.defaultdict(list)
for i,r in enumerate(RACE): DAY[(r[0],r[1])].append((r[2],i))
def pencere(): 
    for k,v in DAY.items():
        v=sorted(v)
        if len(v)>=6 and DT[ofsA[v[0][1]]]>='2025-01-01':
            yield [i for _,i in v[:6]]
            if len(v)>=8: yield [i for _,i in v[-6:]]
W=list(pencere())
INV=np.zeros(len(ofsA))
for i,(o,n) in enumerate(zip(ofsA,nA)):
    pm=P[o:o+n]/P[o:o+n].sum(); INV[i]=1/pm[int(np.argmax(Y[o:o+n]))]
def kdin(i):   # 80% kapsama hedefi tablosu (bölüm 6): düşük 3 (9+ at 4), orta 4, yüksek 5 (12-14 at 6, 15+ at 7)
    c=SC[i];a=atb[i]
    return (3 if a==0 else 4) if c==0 else 4 if c==1 else (5 if a<=1 else 6 if a==2 else 7)
STR={'mevcut kural (3/4/5)':lambda i:KR[i],'dinamik (80% hedef tablosu)':kdin,'sabit 3':lambda i:3,'sabit 4':lambda i:4,'sabit 5':lambda i:5,'kural + 1 (12+ at)':lambda i:KR[i]+(1 if atb[i]>=2 else 0),'kural + 1 (yüksek) ve 12+ at +1':lambda i:KR[i]+(1 if SC[i]==2 else 0)+(1 if atb[i]>=2 else 0)}
OUT+=['## 7) Altılı geriye dönük test (sınama dönemi, aynı hipodromda 1–6 ve son 6 koşu penceresi)','',f'{len(W)} pencere. İsabet = 6 koşunun kazananı da listede (çarpanlı sıralama, ilk K). Kolon = listelerin çarpımı; maliyet 1,25 TL/kolon. Ödeme verisi yok: getiri endeksi = isabet edilen pencerelerde 6 kazananın piyasa ters olasılıkları çarpımı toplamı / toplam kolon (ödeme ≈ ganyan çarpımı varsayımı, ölçek sabiti sadeleşir; yalnızca stratejiler arasında göreli; mevcut kural = 100).','','| Strateji | İsabet | Ortalama kolon | Ortalama maliyet (TL) | İsabet başına maliyet (TL) | Getiri endeksi |','|---|---|---|---|---|---|']
SON7=[]
for ad,fk in STR.items():
    hit=0;kol=[];pay=0.0
    for w in W:
        ks=[min(fk(i),int(nA[np.searchsorted(ofsA,ofsA[i])])) for i in w]; kol.append(math.prod(ks))
        if all(RWA[i]<=k for i,k in zip(w,ks)): hit+=1; pay+=math.prod(INV[i] for i in w)
    kol=np.array(kol,float); SON7.append((ad,hit,kol,pay))
ref=SON7[0][3]/SON7[0][2].sum()
for ad,hit,kol,pay in SON7:
    h=hit/len(W); OUT.append(f'| {ad} | %{100*h:.1f} ({hit}/{len(W)}) | {kol.mean():,.0f} | {1.25*kol.mean():,.0f} | {1.25*kol.mean()/h if h else float("inf"):,.0f} | {100*(pay/kol.sum())/ref:.0f} |')
OUT.append('')
open(os.path.join(K,'veri','egitim_4_8.md'),'w',encoding='utf-8').write('\n'.join(OUT)+'\n')
print('\n'.join(OUT))
