"""Jokey değiştiren atlar ve segment riskinin risk sınıfına katılması (29.11, kullanıcı: 'kat ve jokey değiştiren atları da analiz et').
Kullanım: egitim_9_10.py -> veri/egitim_9_10.md. Girdi: carpan_egit.py dizileri (EGITIM_CACHE=<npz> ya da içe aktarma) + at_gecmisi. Eğitim 2022–2024, sınama 2025–2026.
Bölüm A: jokey değişimi (önceki koşusundaki jokeyden farklı) A/E, yükseliş/düşüş (yeni–eski jokey genel A/E farkı), uzun atlardaki payı, 27 özelliğe artımlı katkı. Bölüm B: segmentin (ırk+çeşit+at sayısı) geçmiş 'kazanan ilk 3 dışı' oranı yüksekse risk sınıfını bir kademe yükseltme kuralı, altılı geriye dönük testle.
Yalnızca okur; yazar veri/egitim_9_10.md."""
import os,sys,glob,gzip,csv,io,math,json,collections,datetime
import numpy as np
K=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,os.path.join(K,'scripts')); import kosu_tipi as KT
CP=os.environ.get('EGITIM_CACHE')
if CP and os.path.exists(CP): Z=np.load(CP,allow_pickle=True); X,LP,Y,RID,DT=Z['X'],Z['LP'],Z['Y'],Z['RID'],Z['DT']
else:
    import carpan_egit as C; X,LP,Y,RID,DT=C.X,C.LP,C.Y,C.RID,C.DT
tr=DT<'2025-01-01'; te=~tr; N=len(Y); P=np.exp(LP)
def f(v):
    try: return float(str(v).replace(',','.'))
    except Exception: return None
R=collections.defaultdict(list)
for fn in sorted(glob.glob(os.path.join(K,'veri','at_gecmisi','*','*.csv.gz'))):
    for r in csv.DictReader(io.TextIOWrapper(gzip.open(fn),encoding='utf-8')): R[(r['tarih'],r['hip'],r['kosu'])].append(r)
HIPS=['Adana','Ankara','Antalya','Bursa','Diyarbakır','Elazığ','İstanbul','İzmir','Kocaeli','Şanlıurfa']
AILE=['Şartlı','Handikap','KV','Grup','Satış','Açık','Listed','Maiden (kazanmamışlar)','Diğer']; PIST=['Kum','Çim','Sentetik']
def feat(pp,hp,kl,irk,mesafe,wd,pist,hip,aile,saat):   # kosu_riski_v2.feat
    sp=np.sort(pp)[::-1]; hpv=[x for x in hp if x]; klv=[x for x in kl if x]
    return [float(pp[pp<.10].sum()),len(pp),float(sp[0]),float(sp[1]),float(sp[2]),-float(np.sum(pp*np.log(pp))),float(sp[0]-sp[1]),
            float(np.std(hpv)) if len(hpv)>2 else -1,float(max(hpv)-min(hpv)) if len(hpv)>2 else -1,float(np.std(klv)) if len(klv)>2 else -1,float(max(klv)-min(klv)) if len(klv)>2 else -1,
            irk,float(mesafe or 0),wd,PIST.index(pist) if pist in PIST else 3,HIPS.index(hip) if hip in HIPS else -1,AILE.index(aile) if aile in AILE else -1,saat]
JA=collections.defaultdict(lambda:[0,0,0.0]); LASTJ={}
JD=[];AEN=[];AEO=[];V2F=[];RACE=[]
for key in sorted(R):
    rs=R[key]; g=[f(r['ganyan']) for r in rs]
    gec=len(rs)>=5 and not any(x is None or x<=1 for x in g) and sum(r['sonuc'].strip()=='1' for r in rs)==1
    if gec and key[0]>='2022-01-01':
        sv=sum(1/x for x in g); pp=np.array([1/x/sv for x in g]); hp=[f(r['hp']) for r in rs]; kl=[f(r['kilo']) for r in rs]
        for r in rs:
            j=(r['jokey'] or '').strip(); oj=LASTJ.get(r['kod'])
            if oj is None: JD.append(-1)
            else: JD.append(int(oj!=j))
            a=JA[j]; AEN.append(a[1]/a[2] if a[0]>=50 and a[2]>0 else np.nan)
            b=JA[oj] if oj is not None else None; AEO.append(b[1]/b[2] if b and b[0]>=50 and b[2]>0 else np.nan)
        t=KT.tur(rs[0]['tur'] or ''); gr=(rs[0]['grup'] or '').strip(); saat=rs[0]['saat'][:2]
        V2F.append(feat(pp,hp,kl,int(gr.endswith('A')),f(rs[0]['mesafe']),datetime.date.fromisoformat(key[0]).weekday(),(rs[0]['pist'] or '').strip(),key[1],KT.aile(t),float(saat) if saat.isdigit() else -1))
        RACE.append((key[0],key[1],int(key[2]) if key[2].isdigit() else 0,len(rs),KT.aile(t),'Arap' if gr.endswith('A') else 'İng'))
    if gec:
        sv2=sum(1/x for x in g)
        for r,x in zip(rs,g):
            a=JA[(r['jokey'] or '').strip()]; a[0]+=1; a[1]+=(r['sonuc'].strip()=='1'); a[2]+=(1/x)/sv2
    for r in rs: LASTJ[r['kod']]=(r['jokey'] or '').strip()
JD=np.array(JD);AEN=np.array(AEN);AEO=np.array(AEO);V2F=np.array(V2F)
assert len(JD)==N and len(V2F)==len(set(RID)),(len(JD),N)
def parca(mask):
    idx=np.where(mask)[0]; r=RID[idx]; ofs=np.r_[0,np.where(np.diff(r)!=0)[0]+1]; return idx,ofs
def fit(Xa,mask,lam=1.0,it=30):
    idx,ofs=parca(mask); Xm=Xa[idx]; lp=LP[idx]; y=Y[idx]; n=np.diff(np.r_[ofs,len(idx)]); b=np.zeros(Xm.shape[1])
    for _ in range(it):
        s=lp+Xm@b; mx=np.maximum.reduceat(s,ofs); e=np.exp(s-np.repeat(mx,n)); z=np.add.reduceat(e,ofs); q=e/np.repeat(z,n)
        ex=np.add.reduceat(Xm*q[:,None],ofs); grad=(Xm*y[:,None]).sum(0)-ex.sum(0)-lam*b
        A=(Xm*q[:,None]).T@Xm; Hs=A-ex.T@ex+lam*np.eye(len(b)); d=np.linalg.solve(Hs,grad); b=b+d
        if np.abs(d).max()<1e-8: break
    return b,np.sqrt(np.diag(np.linalg.inv(Hs)))
def kayip(Xa,b,mask):
    idx,ofs=parca(mask); n=np.diff(np.r_[ofs,len(idx)]); s=LP[idx]+(Xa[idx]@b if b is not None else 0); y=Y[idx]
    mx=np.maximum.reduceat(s,ofs); z=np.add.reduceat(np.exp(s-np.repeat(mx,n)),ofs); return np.log(z)+mx-np.add.reduceat(s*y,ofs)
C27=[i for i in range(X.shape[1]) if i!=17]; X27=X[:,C27]
base=kayip(X27,None,te); b27,_=fit(X27,tr); L27=kayip(X27,b27,te)
OUT=['# Jokey değiştiren atlar ve segment riski','',f'Eğitim 2022–2024, sınama 2025–2026. Referans: 27 özellikli çarpan piyasaya göre {1000*(base-L27).mean():+.2f} (×1000 log-kayıp).','','## A) Jokey değiştiren atlar','','"Değişti" = bir önceki startındaki jokeyden farklı jokey. A/E = kazanma / piyasadan beklenen (kapanış ganyanı), z=(w-e)/sqrt(e).','','| Grup | At | Kazanma | A/E | z | uzun at (p<%10) A/E | orta (%10–25) A/E | favori (≥%25) A/E |','|---|---|---|---|---|---|---|---|']
def satir(ad,m):
    def ae(mm): 
        e=P[mm].sum(); w=Y[mm].sum(); return (w/e,(w-e)/math.sqrt(e),int(mm.sum()),int(w)) if e>0 and mm.sum()>=50 else None
    a=ae(m); 
    if not a: return
    c=[ae(m&(P<.10)),ae(m&(P>=.10)&(P<.25)),ae(m&(P>=.25))]
    OUT.append(f'| {ad} | {a[2]:,} | {a[3]:,} | {a[0]:.2f} | {a[1]:+.1f} | '+' | '.join(f'{x[0]:.2f} (z {x[1]:+.1f})' if x else '—' for x in c)+' |')
dd=AEN-AEO
satir('tüm atlar',np.ones(N,bool))
satir('jokey değişmedi',JD==0); satir('**jokey değişti**',JD==1); satir('ilk koşu (önceki jokey yok)',JD==-1)
satir('değişti, yeni jokey A/E ≥1,10',(JD==1)&(AEN>=1.10)); satir('değişti, yeni jokey A/E ≤0,90',(JD==1)&(AEN<=0.90))
satir('değişti, yeni jokey eskisinden iyi (fark ≥ +0,15)',(JD==1)&(dd>=0.15)); satir('değişti, yeni jokey eskisinden kötü (fark ≤ −0,15)',(JD==1)&(dd<=-0.15)); satir('değişti, fark ±0,15 içinde',(JD==1)&(np.abs(dd)<0.15))
OUT+=['','Sınama dönemi (2025–2026) yalnızca:','','| Grup | At | Kazanma | A/E | z | uzun at (p<%10) A/E | orta (%10–25) A/E | favori (≥%25) A/E |','|---|---|---|---|---|---|---|---|']
for ad,m in (('jokey değişmedi',JD==0),('**jokey değişti**',JD==1),('değişti, yeni jokey eskisinden iyi',(JD==1)&(dd>=0.15)),('değişti, yeni jokey eskisinden kötü',(JD==1)&(dd<=-0.15))): satir(ad,m&te)
# gözden kaçan kazananlar içinde pay
wm=(Y==1); g10=(1/P>=9.0)   # ganyan>=10 yaklaşık: kapanış ganyanı ~ 1/p / aşırı yuvarlama; sürpriz = p<0.10
sur=wm&(P<0.10); tum_uzun=(P<0.10)
OUT+=['',f'Uzun atlar (p<%10) içinde jokey değiştirenlerin payı: tüm uzun at-startlarda %{100*(JD[tum_uzun]==1).mean():.1f}, uzun ata sahip kazananlarda %{100*(JD[sur]==1).mean():.1f} ({int(sur.sum())} kazanan). Karşılaştırma: tüm atlarda %{100*(JD==1).mean():.1f}.','']
# artımlı katkı
jd=(JD==1).astype(float); jup=np.where((JD==1)&~np.isnan(dd),np.clip(dd,-1,1),0.0); jall=np.c_[jd,jup]
Xa=np.c_[X27,jall]; ba,sea=fit(Xa,tr); La=kayip(Xa,ba,te); d=L27-La
OUT+=[f'27 özelliğe jokey değişimi (jd) ve yeni–eski jokey A/E farkı (jup) eklenince sınama: piyasaya göre {1000*(base-La).mean():+.2f}, 27 özelliğe göre **{1000*d.mean():+.2f} ± {1000*d.std(ddof=1)/math.sqrt(len(d)):.2f}**. Ağırlıklar: jd b={ba[-2]:+.3f} ± {sea[-2]:.3f}, jup b={ba[-1]:+.3f} ± {sea[-1]:.3f}.','']
# ---- B) segment riski
def tahmin(trees,fv):
    raw=0.0
    for n in trees:
        while 'leaf_value' not in n: n=n['left_child'] if fv[n['split_feature']]<=n['threshold'] else n['right_child']
        raw+=n['leaf_value']
    return 1/(1+math.exp(-raw))
MJ=json.load(open(os.path.join(K,'veri','kosu_riski','v2_model.json'),encoding='utf-8')); T3=MJ['agaclar3']; Q3=MJ['q3']
pr3=np.array([tahmin(T3,v) for v in V2F]); sc2=np.where(pr3<=Q3[0],0,np.where(pr3<=Q3[1],1,2)); psv=V2F[:,0]; scp=np.where(psv<=.198,0,np.where(psv<=.31,1,2)); SC=np.maximum(sc2,scp)
ofsA=np.r_[0,np.where(np.diff(RID)!=0)[0]+1]; nA=np.diff(np.r_[ofsA,N]); race_te=np.array([DT[o]>='2025-01-01' for o in ofsA]); race_tr=~race_te
b27a,_=fit(X27,tr); sA=LP+X27@b27a; mx=np.maximum.reduceat(sA,ofsA); eA=np.exp(sA-np.repeat(mx,nA)); PA=eA/np.repeat(np.add.reduceat(eA,ofsA),nA)
def rank_win(p):
    out=np.zeros(len(ofsA),int)
    for i,(o,n) in enumerate(zip(ofsA,nA)):
        pp=p[o:o+n]; w=int(np.argmax(Y[o:o+n])); out[i]=1+int((pp>pp[w]).sum())
    return out
RWA=rank_win(PA); RWM=rank_win(P)
atb=np.array([0 if r[3]<=8 else 1 if r[3]<=11 else 2 if r[3]<=14 else 3 for r in RACE]); ATN=['5-8 at','9-11 at','12-14 at','15+ at']
seg=[f'{r[5]} {r[4]} {ATN[a]}' for r,a in zip(RACE,atb)]
cnt=collections.Counter(); miss=collections.Counter()
for i,s in enumerate(seg):
    if race_tr[i]: cnt[s]+=1; miss[s]+=int(RWM[i]>3)
glob_m=np.mean(RWM[race_tr]>3)
rate=np.array([miss[s]/cnt[s] if cnt[s]>=100 else glob_m for s in seg])
INV=np.zeros(len(ofsA))
for i,(o,n) in enumerate(zip(ofsA,nA)): pm=P[o:o+n]/P[o:o+n].sum(); INV[i]=1/pm[int(np.argmax(Y[o:o+n]))]
def kdin(c,a): return (3 if a==0 else 4) if c==0 else 4 if c==1 else (5 if a<=1 else 6 if a==2 else 7)
DAY=collections.defaultdict(list)
for i,r in enumerate(RACE): DAY[(r[0],r[1])].append((r[2],i))
W=[]
for k,v in DAY.items():
    v=sorted(v)
    if len(v)>=6 and DT[ofsA[v[0][1]]]>='2025-01-01':
        W.append([i for _,i in v[:6]])
        if len(v)>=8: W.append([i for _,i in v[-6:]])
OUT+=['## B) Segment riskinin risk sınıfına katılması','',"Kural: koşunun segmentinin (ırk + çeşit + at sayısı bandı) geçmiş 'kazanan piyasa ilk 3 dışı' oranı (yalnız 2022–2024 eğitim koşularından, ≥100 koşu) eşiği aşıyorsa sınıf bir kademe yükselir (en çok yüksek). Genel oran %"+f'{100*glob_m:.0f}.','','| Eşik | Yükselen koşu (sınama) | Yükselenlerde kapsama (mevcut K) | Yükselenlerde kapsama (yeni K) | Altılı isabet | Ortalama kolon | Getiri endeksi |','|---|---|---|---|---|---|---|']
def degerlendir(thr):
    SC2=np.minimum(2,SC+(rate>=thr).astype(int)) if thr is not None else SC
    hit=0;kol=[];pay=0.0
    for w in W:
        ks=[min(kdin(SC2[i],atb[i]),int(nA[np.searchsorted(ofsA,ofsA[i])])) for i in w]; kol.append(math.prod(ks))
        if all(RWA[i]<=k for i,k in zip(w,ks)): hit+=1; pay+=math.prod(INV[i] for i in w)
    kol=np.array(kol,float); return SC2,hit/len(W),kol,pay
SC0,h0,k0,p0=degerlendir(None); ref=p0/k0.sum()
OUT.append(f'| (yok, mevcut dinamik) | 0 | — | — | %{100*h0:.1f} | {k0.mean():,.0f} | 100 |')
for thr in (0.38,0.40,0.42,0.45):
    SC2,h,kol,pay=degerlendir(thr); yuk=race_te&(SC2>SC)
    if yuk.sum()==0: OUT.append(f'| ≥%{100*thr:.0f} | 0 | — | — | %{100*h:.1f} | {kol.mean():,.0f} | — |'); continue
    kk_eski=np.array([min(kdin(SC[i],atb[i]),nA[i]) for i in np.where(yuk)[0]]); kk_yeni=np.array([min(kdin(SC2[i],atb[i]),nA[i]) for i in np.where(yuk)[0]])
    cap_e=np.mean(RWA[yuk]<=kk_eski); cap_y=np.mean(RWA[yuk]<=kk_yeni)
    OUT.append(f'| ≥%{100*thr:.0f} | {int(yuk.sum())} | %{100*cap_e:.0f} | %{100*cap_y:.0f} | %{100*h:.1f} | {kol.mean():,.0f} | {100*(pay/kol.sum())/ref:.0f} |')
OUT.append('')
open(os.path.join(K,'veri','egitim_9_10.md'),'w',encoding='utf-8').write('\n'.join(OUT)+'\n')
print('\n'.join(OUT))
