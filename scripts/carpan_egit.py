"""Çarpanları birlikte EĞİT ve zaman bölmesiyle sına (28.11-29.11, kullanıcı: "1'den başla"). Kullanım: carpan_egit.py -> veri/carpan_egit.md, veri/carpan_agirliklar.json
Model: koşu içi koşullu logit. skor_i = a*log(p_piyasa_i) + sum_k b_k * x_ik ; kazanan olasılığı = softmax(skor). Özellikler hipodrom sicili (HS), mesafe sicili (MS), apranti (AP), jokey A/E (JK) bayrakları; hepsi koşudan ÖNCEKİ geçmişten (kronolojik, sızıntısız).
Eğitim 2022-01..2024-12, sınama 2025-01..2026 (ileri bakış yok: ağırlıklar yalnız eğitim döneminden). Karşılaştırma: piyasa, mevcut sabit çarpanlar, eğitilmiş ağırlıklar (bayrak jokey / sürekli jokey / piyasa üssü ile). Ölçü: sınama döneminde kazananın log-kaybı farkı (piyasa - model, x1000, koşu başına, ± SE eşleşmiş).
Yalnızca okur; yazar veri/carpan_egit.md ve veri/carpan_agirliklar.json."""
import os,glob,gzip,csv,io,math,collections,re,json,datetime
import numpy as np
K=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def f(v):
    try: return float(str(v).replace(',','.'))
    except Exception: return None
TR=str.maketrans('İıŞşĞğÜüÖöÇç','IiSsGgUuOoCc'); norm=lambda s:s.translate(TR).upper().strip()
AP={}
for fn in sorted(glob.glob(os.path.join(K,'veri','arsiv','ebayi','*.json.gz'))):
    m=re.match(r'(\d{8})_(.+)\.json\.gz',os.path.basename(fn))
    if not m: continue
    t=f'{m.group(1)[:4]}-{m.group(1)[4:6]}-{m.group(1)[6:]}'
    try: J=json.load(gzip.open(fn,'rt',encoding='utf-8'))
    except Exception: continue
    for k in J.get('kosular',[]):
        for a in k.get('atlar',[]): AP[(t,norm(m.group(2)),str(k.get('NO')),norm(a.get('AD','')))]=(f(a.get('APRANTIKILOINDIRIMI')) or 0)
R=collections.defaultdict(list)
for fn in sorted(glob.glob(os.path.join(K,'veri','at_gecmisi','*','*.csv.gz'))):
    for r in csv.DictReader(io.TextIOWrapper(gzip.open(fn),encoding='utf-8')): R[(r['tarih'],r['hip'],r['kosu'])].append(r)
H=collections.defaultdict(list); HS=collections.defaultdict(lambda:[0,0,0]); JA=collections.defaultdict(lambda:[0,0,0.0])
LAST={}   # kod -> son start tarihi (KGS)
LASTJ={}  # kod -> önceki startındaki jokey (jup)
TA=collections.defaultdict(lambda:[0,0,0.0]); SA=collections.defaultdict(lambda:[0,0,0.0]); KA=collections.defaultdict(lambda:[0,0,0.0]); JP=collections.defaultdict(lambda:[0,0,0.0])   # antrenör, sahip, at, jokey-at: n,w,e
SOY=os.environ.get('SOY')=='1'   # SOY=1: baba/anne/anne babası mesafe uyumu testi (canlı ağırlık dosyalarını YAZMAZ)
BND=lambda m:0 if m<=1400 else 1 if m<1800 else 2
SD={a:collections.defaultdict(lambda:[[0,0,0.0] for _ in range(3)]) for a in ('baba','anne','annebaba')}
SK={'baba':(20,100),'anne':(5,10),'annebaba':(20,100)}
def soy_x(a,ad,bd):
    k,nm=SK[a]; T=SD[a][ad] if ad in SD[a] else None
    if not T or bd<0 or T[bd][0]<nm: return 0.0
    n=sum(t[0] for t in T); w=sum(t[1] for t in T); e=sum(t[2] for t in T)
    return math.log((T[bd][1]+k)/(T[bd][2]+k))-math.log((w+k)/(e+k))
def st(L): return (len(L),sum(1 for x in L if x[1]==1),sum(1 for x in L if x[1] and x[1]<=3))
NAMES=['hs_win30','hs_top50','hs_nowin','ms_win30','ms_top50_only','ms_nodist_long','ms_nowin_long','ms_kisa_kotu','ms_kisa_iyi','ap_hand','ap_agir','jk_hi','jk_lo','jk_cont','ant_cont','sahip_cont','at_cont','jokeyat_cont','hp_z','hp_rank','kilo_fark','kulvar_ic','kulvar_no','kgs_14','kgs_29_60','kgs_61_120','kgs_120p','kgs_ilk','jup']
if SOY: NAMES+=['baba_mes','anne_mes','annebaba_mes']
XS=[];LP=[];Y=[];RID=[];DT=[]
rid=0
for key in sorted(R):
    rs=R[key]; g=[f(r['ganyan']) for r in rs]
    gecerli=len(rs)>=5 and not any(x is None or x<=1 for x in g) and sum(r['sonuc'].strip()=='1' for r in rs)==1
    if gecerli and key[0]>='2022-01-01':
        sv=sum(1/x for x in g); m=f(rs[0]['mesafe']) or 0; hand=(rs[0]['tur'] or '').lower().startswith('handikap')
        kl=[f(r['kilo']) or 0 for r in rs]; sp=(max(kl)-min(kl)) if all(kl) else 0
        hpl=[f(r['hp']) for r in rs]; hpv=[v for v in hpl if v]; mu=np.mean(hpv) if len(hpv)>2 else None; klv=[v for v in kl if v]; d0=datetime.date.fromisoformat(key[0])
        for i,r in enumerate(rs):
            p=(1/g[i])/sv; h=H[r['kod']]; hs=HS[(r['kod'],key[1])]; ja=JA[(r['jokey'] or '').strip()]
            yak=st([v for v in h if abs(v[0]-m)<=200]); ks=st([v for v in h if v[0]<=1500])
            win30=yak[0]>=3 and yak[1]/yak[0]>=.30; top50=yak[0]>=3 and yak[2]/yak[0]>=.50
            ap=(AP.get((key[0],norm(key[1]),key[2],norm(r['at']))) or 0)>0; kr=1+sum(x>kl[i] for x in kl) if kl[i] else 99
            ae=(ja[1]/ja[2]) if ja[0]>=200 and ja[2]>0 else None
            x=[float(hs[0]>=3 and hs[1]/hs[0]>=.30),float(hs[0]>=3 and hs[2]/hs[0]>=.50),float(hs[0]>=3 and hs[1]==0),
               float(win30),float(top50 and not win30),float(p<.10 and m>0 and yak[0]==0),float(p<.10 and yak[0]>=3 and yak[1]==0),
               float(m and m<=1500 and ks[0]>=4 and ks[2]==0),float(m and m<=1500 and ks[0]>=3 and ks[2]/ks[0]>=.5),
               float(ap and hand and not (sp>=8 and kr<=3)),float(ap and hand and sp>=8 and kr<=3),
               float(ae is not None and ae>=1.10),float(ae is not None and ae<=0.90),
               math.log((ja[1]+20)/(ja[2]+20)) if ja[0]>=50 else 0.0]
            ta=TA[(r['antrenor'] or '').strip()]; sa=SA[(r['sahip'] or '').strip()]; ka=KA[r['kod']]; jp=JP[((r['jokey'] or '').strip(),r['kod'])]
            x+=[math.log((ta[1]+20)/(ta[2]+20)) if ta[0]>=50 else 0.0, math.log((sa[1]+20)/(sa[2]+20)) if sa[0]>=50 else 0.0,
                math.log((ka[1]+0.5)/(ka[2]+0.5)) if ka[0]>=3 else 0.0, math.log((jp[1]+0.3)/(jp[2]+0.3)) if jp[0]>=3 else 0.0]
            st_=f(r['start']); kul=float(st_ if st_ else 0); l_=LAST.get(r['kod']); kg=(d0-datetime.date.fromisoformat(l_)).days if l_ else -1
            x+=[((hpl[i]-mu)/10.0 if hpl[i] and mu is not None else 0.0),(sum(1 for v in hpv if v>hpl[i])/len(hpv) if hpl[i] and len(hpv)>2 else 0.5),((kl[i]-max(klv))/5.0 if kl[i] and len(klv)>2 else 0.0),
                float(0<kul<=3),kul/10.0,float(0<=kg<=14),float(29<=kg<=60),float(61<=kg<=120),float(kg>120),float(kg<0)]
            oj=LASTJ.get(r['kod']); jn=(r['jokey'] or '').strip(); b_=JA[oj] if oj is not None else None
            aen=(ja[1]/ja[2]) if ja[0]>=50 and ja[2]>0 else None; aeo=(b_[1]/b_[2]) if b_ and b_[0]>=50 and b_[2]>0 else None
            x+=[float(max(-1.0,min(1.0,aen-aeo))) if (oj is not None and oj!=jn and aen is not None and aeo is not None) else 0.0]   # jup: yeni jokey genel A/E - önceki jokey genel A/E (jokey değiştiyse)
            if SOY:
                bd=BND(m) if m else -1
                x+=[soy_x('baba',(r['baba'] or '').strip(),bd),soy_x('anne',(r['anne'] or '').strip(),bd),soy_x('annebaba',(r['annebaba'] or '').strip(),bd)]
            XS.append(x);LP.append(math.log(p));Y.append(float(r['sonuc'].strip()=='1'));RID.append(rid);DT.append(key[0])
        rid+=1
    if gecerli:
        sv2=sum(1/x for x in g)
        for r,x in zip(rs,g):
            w1=(r['sonuc'].strip()=='1'); e1=(1/x)/sv2
            if SOY and (f(rs[0]['mesafe']) or 0):
                bd2=BND(f(rs[0]['mesafe']))
                for an in ('baba','anne','annebaba'):
                    nm_=(r[an] or '').strip()
                    if nm_:
                        t=SD[an][nm_][bd2]; t[0]+=1; t[1]+=w1; t[2]+=e1
            for a in (JA[(r['jokey'] or '').strip()],TA[(r['antrenor'] or '').strip()],SA[(r['sahip'] or '').strip()],KA[r['kod']],JP[((r['jokey'] or '').strip(),r['kod'])]): a[0]+=1; a[1]+=w1; a[2]+=e1
    for r in rs:
        sn=r['sonuc'].strip(); s=int(sn) if sn.isdigit() else None
        LAST[r['kod']]=key[0]
        LASTJ[r['kod']]=(r['jokey'] or '').strip()
        H[r['kod']].append((f(r['mesafe']) or 0,s,(r['pist'] or '').strip()))
        x=HS[(r['kod'],key[1])]; x[0]+=1; x[1]+=(s==1); x[2]+=bool(s and s<=3)
X=np.array(XS);LP=np.array(LP);Y=np.array(Y);RID=np.array(RID);DT=np.array(DT)
if os.environ.get('DUMP'):   # DUMP=<dosya.npz>: özellik matrisini yaz ve çık (liste_egit.py kullanır; canlı dosyaları yazmaz)
    np.savez_compressed(os.environ['DUMP'],X=X,LP=LP,Y=Y,RID=RID,DT=DT,NAMES=np.array(NAMES)); print('dump',X.shape); raise SystemExit
tr=DT<'2025-01-01';te=~tr
def parca(mask):
    idx=np.where(mask)[0]; r=RID[idx]; ofs=np.r_[0,np.where(np.diff(r)!=0)[0]+1]
    return idx,ofs
def fit(mask,cols,piyasa_us=False,lam=1.0,it=30):
    idx,ofs=parca(mask); Xm=X[idx][:,cols]; lp=LP[idx]; y=Y[idx]
    if piyasa_us: Xm=np.c_[lp,Xm]; off=np.zeros_like(lp)
    else: off=lp
    b=np.zeros(Xm.shape[1]); 
    if piyasa_us: b[0]=1.0
    pen=np.full(len(b),lam); 
    if piyasa_us: pen[0]=0
    for _ in range(it):
        s=off+Xm@b; mx=np.maximum.reduceat(s,ofs); e=np.exp(s-np.repeat(mx,np.diff(np.r_[ofs,len(s)]))); z=np.add.reduceat(e,ofs); q=e/np.repeat(z,np.diff(np.r_[ofs,len(s)]))
        ex=np.add.reduceat(Xm*q[:,None],ofs)
        grad=Xm.T@(y)-ex.sum(0); 
        # beklenen x toplamı: sum_race sum_i q x = ex.sum
        grad=(Xm*y[:,None]).sum(0)-ex.sum(0)
        if piyasa_us: grad=grad-pen*(b-np.r_[1.0,np.zeros(len(b)-1)])
        else: grad=grad-pen*b
        A=(Xm*q[:,None]).T@Xm; Hs=A-ex.T@ex; Hs=Hs+np.diag(pen)
        d=np.linalg.solve(Hs,grad); b=b+d
        if np.abs(d).max()<1e-8: break
    se=np.sqrt(np.diag(np.linalg.inv(Hs)))
    return b,se
def kayip(mask,cols,b,piyasa_us=False,sabit=None):
    idx,ofs=parca(mask); lp=LP[idx]; y=Y[idx]; n=np.diff(np.r_[ofs,len(idx)])
    if sabit is not None: s=lp+sabit[idx]
    elif piyasa_us: s=b[0]*lp+X[idx][:,cols]@b[1:]
    else: s=lp+X[idx][:,cols]@b
    mx=np.maximum.reduceat(s,ofs); z=np.add.reduceat(np.exp(s-np.repeat(mx,n)),ofs)+0
    lse=np.log(z)+mx; sw=np.add.reduceat(s*y,ofs)
    return lse-sw   # koşu başına kayıp
def sabit_log():
    hs=np.where(X[:,2]==1,.93,np.maximum(np.maximum(1.08*X[:,0],1.12*X[:,1]),1.0))
    x=np.ones(len(X)); x=np.where(X[:,3]==1,1.06,np.where(X[:,4]==1,1.04,1.0))
    x=x*np.where(X[:,5]==1,.87,1.0)*np.where(X[:,6]==1,.92,1.0)*np.where(X[:,7]==1,.90,1.0)
    x=np.where((X[:,8]==1)&(x==1.0),1.05,x)
    ap=np.where(X[:,10]==1,.85,np.where(X[:,9]==1,.94,1.0)); jk=np.where(X[:,11]==1,1.08,np.where(X[:,12]==1,.90,1.0))
    return np.log(hs*x*ap*jk)
SAB=sabit_log()
base=kayip(te,None,None,sabit=np.zeros(len(X)))
def fark(L):
    d=base-L; return 1000*d.mean(),1000*d.std(ddof=1)/math.sqrt(len(d))
if SOY:
    BAZ=[i for i in range(len(NAMES)) if NAMES[i] not in ('jokeyat_cont','baba_mes','anne_mes','annebaba_mes')]
    ix={n:i for i,n in enumerate(NAMES)}
    sets=[('Canlı seti (28 özellik, soy yok)',BAZ),('+ baba mesafe uyumu',BAZ+[ix['baba_mes']]),('+ anne mesafe uyumu',BAZ+[ix['anne_mes']]),('+ anne babası mesafe uyumu',BAZ+[ix['annebaba_mes']]),('+ baba + anne',BAZ+[ix['baba_mes'],ix['anne_mes']]),('+ baba + anne + anne babası',BAZ+[ix['baba_mes'],ix['anne_mes'],ix['annebaba_mes']]),('Yalnız 3 soy özelliği',[ix['baba_mes'],ix['anne_mes'],ix['annebaba_mes']])]
    O=['# Soy mesafe uyumu testi (baba, anne, anne babası)','',f'Eğitim 2022–2024, sınama 2025–2026 ({len(set(RID[te])):,} koşu). Özellik = yavruların bu mesafe bandındaki log(A/E) eksi tüm bantlardaki log(A/E) (kısa <=1400, orta 1500–1799, uzun >=1800), yalnızca koşudan ÖNCEKİ yavrular, küçük örnek için yumuşatma (baba/anne babası k=20, bant >=100 start; anne k=5, bant >=10 start). Fark = piyasaya göre sınama log-kaybı iyileşmesi ×1000 ± SE (pozitif = iyi).','','| Model | Sınama farkı | Canlı sete göre ek |','|---|---|---|']
    LB0=None
    for ad,cols in sets:
        b,se=fit(tr,cols); L=kayip(te,cols,b); mm,ss=fark(L)
        if LB0 is None: LB0=L; O.append(f'| {ad} | {mm:+.2f} ± {ss:.2f} | - |')
        else:
            dd=1000*(LB0-L); O.append(f'| {ad} | {mm:+.2f} ± {ss:.2f} | {dd.mean():+.2f} ± {dd.std(ddof=1)/math.sqrt(len(dd)):.2f} |')
        if 'Yalnız' not in ad and len(cols)>len(BAZ):
            O.append('|  ↳ b: '+', '.join(f'{NAMES[c]} {bb:+.3f}±{s_:.3f}' for c,bb,s_ in zip(cols,b,se) if c not in BAZ)+' | |')
    open(os.path.join(K,'veri','soy_mesafe_testi.md'),'w',encoding='utf-8').write('\n'.join(O)+'\n'); print('\n'.join(O)); raise SystemExit
ESKI=list(range(14)); YENI=[14,15,16,17]
modeller=[('Mevcut sabit çarpanlar (HS+MS+AP+JK)',None,None,False,SAB),
 ('Eğitilmiş: eski 14 özellik',ESKI,None,False,None),
 ('+ antrenör A/E',ESKI+[14],None,False,None),
 ('+ sahip A/E',ESKI+[15],None,False,None),
 ('+ antrenör ve sahip A/E',ESKI+[14,15],None,False,None),
 ('+ atın kendi A/E',ESKI+[16],None,False,None),
 ('+ jokey-at uyumu',ESKI+[17],None,False,None),
 ('+ atın kendi A/E ve jokey-at uyumu',ESKI+[16,17],None,False,None),
 ('Eğitilmiş: tüm 18 özellik',list(range(18)),None,False,None),
 ('Eğitilmiş: tüm 18 + piyasa üssü',list(range(18)),None,True,None),
 ('Canlı seti: jokey-at hariç 28 özellik (+ HP z, HP sırası, kilo farkı, kulvar, KGS, jokey yükselişi)',[i for i in range(len(NAMES)) if i!=17],None,False,None),
 ('Yalnız yeni 4 özellik (antrenör, sahip, at, jokey-at)',YENI,None,False,None),
 ('Yalnız jokey (jk_hi, jk_lo, jk_cont)',[11,12,13],None,False,None)]
OUT=['# Çarpanları birlikte eğitme testi','',f'Eğitim 2022–2024 ({int(tr.sum()):,} at, {len(set(RID[tr])):,} koşu), sınama 2025–2026 ({int(te.sum()):,} at, {len(set(RID[te])):,} koşu). Ölçü: sınamada piyasaya göre kazananın log-kaybı farkı, koşu başına ×1000, ± eşleşmiş SE. Pozitif = piyasadan iyi. Ağırlıklar yalnız eğitim döneminde bulundu (ileri bakış yok).','',
 '| Model | Sınama farkı (×1000) |','|---|---|']
SON={}
for ad,cols,_,pu,sab in modeller:
    if sab is not None: L=kayip(te,None,None,sabit=sab); mm,ss=fark(L); OUT.append(f'| {ad} | {mm:+.2f} ± {ss:.2f} |'); continue
    b,se=fit(tr,cols,piyasa_us=pu); L=kayip(te,cols,b,piyasa_us=pu); mm,ss=fark(L); OUT.append(f'| {ad} | {mm:+.2f} ± {ss:.2f} |')
    SON[ad]={'cols':[NAMES[c] for c in cols],'b':b.tolist(),'se':se.tolist(),'piyasa_us':pu}
b,se=fit(tr,list(range(18)),piyasa_us=False)
OUT+=['','## Eğitilmiş ağırlıklar (tüm 18 özellik; b = log-çarpan, çarpan = exp(b); eğitim dönemi)','','| Özellik | b | SE | çarpan |','|---|---|---|---|']
for n,bb,ss in zip(NAMES,b,se): OUT.append(f'| {n} | {bb:+.3f} | {ss:.3f} | ×{math.exp(bb):.3f} |')
OUT+=['','Karşılaştırma için mevcut sabit çarpanlar: hs_win30 ×1,08, hs_top50 ×1,12, hs_nowin ×0,93, ms_win30 ×1,06, ms_top50_only ×1,04, ms_nodist_long ×0,87, ms_nowin_long ×0,92, ms_kisa_kotu ×0,90, ms_kisa_iyi ×1,05, ap_hand ×0,94, ap_agir ×0,85, jk_hi ×1,08, jk_lo ×0,90.']
SON['tum18_agirlik']={'ozellik':NAMES,'b':b.tolist(),'se':se.tolist(),'egitim':'2022-2024'}
open(os.path.join(K,'veri','carpan_egit.md'),'w',encoding='utf-8').write('\n'.join(OUT)+'\n')
json.dump(SON,open(os.path.join(K,'veri','carpan_agirliklar.json'),'w',encoding='utf-8'),ensure_ascii=False)
print('\n'.join(OUT))

# --- ek: eğitilmiş ve sabit çarpanlar arasında eşleşmiş fark; sınama döneminin yarıları; tüm veriyle yeniden eğitilmiş ağırlıklar
colsF=list(range(18)); bF,_=fit(tr,colsF)
LF=kayip(te,colsF,bF); LS=kayip(te,None,None,sabit=SAB); LB=kayip(te,None,None,sabit=np.zeros(len(X)))
d=LS-LF; ek=['','## Eğitilmiş (18 özellik) ile mevcut sabit çarpanlar arasındaki fark (sınama, koşu başına ×1000)','',f'Eğitilmiş − sabit: {1000*d.mean():+.2f} ± {1000*d.std(ddof=1)/math.sqrt(len(d)):.2f} (pozitif = eğitilmiş daha iyi).','']
dtest=DT[parca(te)[0]][parca(te)[1]]
orta=sorted(set(dtest))[len(set(dtest))//2]
ek+=['| Sınama yarısı | Sabit çarpanlar | Eğitilmiş (18) |','|---|---|---|']
for ad,sel in (('2025 ve 2026 ilk yarı (<'+orta+')',dtest<orta),('sonraki yarı (>='+orta+')',dtest>=orta)):
    a=1000*(LB-LS)[sel]; c=1000*(LB-LF)[sel]
    ek.append(f'| {ad} | {a.mean():+.2f} ± {a.std(ddof=1)/math.sqrt(len(a)):.2f} | {c.mean():+.2f} ± {c.std(ddof=1)/math.sqrt(len(c)):.2f} |')
allm=np.ones(len(X),bool); bA,seA=fit(allm,colsF)
ek+=['','## Tüm veriyle (2022–2026) yeniden eğitilmiş ağırlıklar (canlıda kullanılırsa bunlar; sınama yok)','','| Özellik | b | SE | çarpan |','|---|---|---|---|']
for n,bb,ss in zip(NAMES,bA,seA): ek.append(f'| {n} | {bb:+.3f} | {ss:.3f} | ×{math.exp(bb):.3f} |')
SON['tum_veri_agirlik']={'ozellik':NAMES,'b':bA.tolist(),'se':seA.tolist(),'egitim':'2022-2026'}
OUT+=ek
open(os.path.join(K,'veri','carpan_egit.md'),'w',encoding='utf-8').write('\n'.join(OUT)+'\n')
json.dump(SON,open(os.path.join(K,'veri','carpan_agirliklar.json'),'w',encoding='utf-8'),ensure_ascii=False)
print('\n'.join(ek))

# --- canlı kullanım: jokey-at uyumu (katkı yok) çıkarılmış 27 özellik, tüm veriyle (2022–2026) eğitilmiş ağırlıklar
c27=[i for i in range(len(NAMES)) if NAMES[i]!='jokeyat_cont']; b27,se27=fit(np.ones(len(X),bool),c27)
SON['canli_agirlik']={'ozellik':[NAMES[i] for i in c27],'b':b27.tolist(),'se':se27.tolist(),'egitim':'2022-2026 tüm veri, ridge lam=1','not':'tahmin_10dk.py bu ağırlıkları kullanır: skor = log(piyasa)+0,5*h2h + sum b*x'}
json.dump(SON,open(os.path.join(K,'veri','carpan_agirliklar.json'),'w',encoding='utf-8'),ensure_ascii=False)
print('canlı',len(c27),'ağırlık yazıldı')
