"""v9 dondurulmuş tahminlerinin (AGF'li / AGF'siz) KALİBRASYONU (2.12, kullanıcı: "kalibrasyonu yap"; calibration-and-ranking skill adımları).
Tüketici: p yüzde olarak gösterilir ve v9 kolu olarak karşılaştırılır (liste BİRLEŞİK_10'dan gelir). Kullanılan değer: veri/tahminler/<gün>_<hip>[_agfsiz].json 'p' (gönderilen değer, dondurulmuş, koşu öncesi). Sonuç: at_gecmisi (kazanan sonuc==1).
Ölçüler: ortalama p / gerçek oran, kalibrasyon eğimi ve sabiti (logit), iki bölmeli güvenilirlik, Brier ve ayrışma, log-kayıp (koşu içi kazanan), alt gruplar. Kalibratör: koşu içi sıcaklık/güç (p^k yeniden normalize) ilk yarı günlerde eğitilip ikinci yarıda sınanır. Yalnızca okur, veri/v9_kalibrasyon.md yazar. Örnek küçük (canlı dondurulmuş tahminler)."""
import os,glob,gzip,csv,io,json,re,math,collections
import numpy as np
K=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ak=lambda s:re.sub(r'\W','',str(s).upper())
W={}
for fn in glob.glob(os.path.join(K,'veri','at_gecmisi','202[56]','*.csv.gz')):
    for r in csv.DictReader(io.TextIOWrapper(gzip.open(fn),encoding='utf-8')):
        if r['sonuc'].strip()=='1': W[(r['tarih'],r['hip'],r['kosu'])]=ak(r['at'])
def yukle(son):
    R=[]   # (gun, hip, kosu, [(p,y)])
    for fn in sorted(glob.glob(os.path.join(K,'veri','tahminler',f'20*{son}.json'))):
        b=os.path.basename(fn)
        if son=='' and ('_agfsiz' in b or '_v8' in b): continue
        gun=b[:10]; hip=b[11:].replace('_agfsiz','').replace('.json','')
        try: J=json.load(open(fn,encoding='utf-8'))
        except Exception: continue
        for k in J:
            w=W.get((gun,hip,str(k['kosu'])))
            if not w or not k.get('atlar'): continue
            pp=[(a['p'],a['agf'],ak(a['ad'])==w,a.get('ganyan')) for a in k['atlar'] if a.get('p') is not None]
            if sum(1 for x in pp if x[2])!=1 or len(pp)<5: continue
            R.append((gun,hip,str(k['kosu']),pp))
    return R
def logit(p): p=np.clip(p,1e-6,1-1e-6); return np.log(p/(1-p))
def slope(p,y):
    x=logit(p); b=np.zeros(2)
    X=np.c_[np.ones(len(x)),x]
    for _ in range(50):
        z=X@b; q=1/(1+np.exp(-z)); g=X.T@(y-q); H=(X*(q*(1-q))[:,None]).T@X+1e-9*np.eye(2); d=np.linalg.solve(H,g); b+=d
        if abs(d).max()<1e-9: break
    return b[0],b[1]
def rel(p,y,kind,n=10):
    if kind=='w': e=np.linspace(0,max(p.max(),1e-9)+1e-9,n+1)
    else: e=np.quantile(p,np.linspace(0,1,n+1)); e[-1]+=1e-9
    out=[]
    for a,b in zip(e[:-1],e[1:]):
        m=(p>=a)&(p<b)
        if m.sum()>0: out.append((m.sum(),p[m].mean(),y[m].mean()))
    return out
def brier_dec(p,y,n=10):
    e=np.quantile(p,np.linspace(0,1,n+1)); e[-1]+=1e-9; bs=((p-y)**2).mean(); ybar=y.mean(); rl=rs=0
    for a,b in zip(e[:-1],e[1:]):
        m=(p>=a)&(p<b)
        if m.sum(): rl+=m.sum()*(p[m].mean()-y[m].mean())**2; rs+=m.sum()*(y[m].mean()-ybar)**2
    return bs,rl/len(p),rs/len(p),ybar*(1-ybar)
def ll_race(R,k=1.0,idx=0):
    t=0
    for g,h,ko,pp in R:
        p=np.array([x[idx] for x in pp]); y=np.array([x[2] for x in pp]); q=np.clip(p,1e-4,None)**k; q/=q.sum(); t+=-math.log(q[y.argmax()])
    return t/len(R)
def piyasa(pp):
    a=np.array([x[1] for x in pp]); a=np.clip(a,1e-3,None); return a/a.sum() if (np.array([x[1] for x in pp])>0).sum()>=len(pp)*0.5 else None
O=['# v9 kalibrasyonu (dondurulmuş canlı tahminler)','','Skill: calibration-and-ranking. Tüketici: v9 p değeri yüzde olarak gösterilir, kol olarak karşılaştırılır; liste uzunluğu/sırası BİRLEŞİK_10\'dan gelir. Değer: dondurulmuş `p` (gönderilen değer). Örnek küçük, sonuçlar yön göstergesi.','']
for ad,son in (("AGF'li",''),("AGF'siz",'_agfsiz')):
    R=yukle(son); gunler=sorted({r[0] for r in R}); mid=gunler[len(gunler)//2]
    p=np.array([x[0] for r in R for x in r[3]]); y=np.array([float(x[2]) for r in R for x in r[3]])
    a,b=slope(p,y); bs,rl,rs,unc=brier_dec(p,y)
    # piyasa referansı (normalize AGF), AGF'si olan koşular
    Rp=[(g,h,k_,[(piyasa(pp)[i],pp[i][1],pp[i][2],0) for i in range(len(pp))]) for g,h,k_,pp in R if piyasa(pp) is not None]
    O+=[f'## {ad}',f'',f'{len(R)} koşu, {len(p)} at-satırı, günler {gunler[0]} – {gunler[-1]} (bölme {mid}). Kazanan oranı {y.mean():.4f}, ortalama p {p.mean():.4f} (oran **{p.mean()/y.mean():.3f}**).','',
        f'- Kalibrasyon eğimi **{b:.2f}**, sabit {a:+.2f} (eğim <1: tahminler fazla uç; >1: fazla temkinli).',
        f'- Brier {bs:.4f} = güvenilirlik {rl:.4f} − ayrışma {rs:.4f} + belirsizlik {unc:.4f}. Sabit oran tahmincisi Brier {unc:.4f}.',
        f'- Koşu içi log-kayıp (kazananın −log p): v9 **{ll_race(R):.4f}**, sabah AGF (dondurma anı, normalize; kapanış değil, adil kıyas DEĞİL) {ll_race(Rp):.4f}, eşit olasılık {np.mean([math.log(len(r[3])) for r in R]):.4f}.','']
    for kind,adk in (('q','eşit sayılı'),('w','eşit genişlikli')):
        O+=[f'| {adk} bölme | At sayısı | Ortalama p | Gerçek oran |','|---|---|---|---|']
        for n,pm,ym in rel(p,y,kind): O.append(f'| | {n} | {pm:.3f} | {ym:.3f} |')
        O.append('')
    # kalibratör: p^k, ilk yarı eğit, ikinci yarı sına
    A=[r for r in R if r[0]<mid]; B=[r for r in R if r[0]>=mid]
    ks=np.arange(0.5,1.81,0.05); kb=min(ks,key=lambda k:ll_race(A,k)); 
    O+=[f'Güç kalibratörü p^k (koşu içi yeniden normalize): ilk yarıda ({len(A)} koşu) en iyi k = **{kb:.2f}**. İkinci yarı ({len(B)} koşu) log-kayıp: ham {ll_race(B):.4f} → kalibreli {ll_race(B,kb):.4f}; sabah AGF (dondurma anı) {ll_race([x for x in Rp if x[0]>=mid]):.4f}.','']
    # alt gruplar: koşu başına at sayısı
    O+=['| Alt grup | Koşu | Ort p / gerçek oran | Eğim | log-kayıp |','|---|---|---|---|---|']
    for gad,fn in (('≤9 at',lambda r:len(r[3])<=9),('10–12 at',lambda r:10<=len(r[3])<=12),('13+ at',lambda r:len(r[3])>=13),('Arap hip.',lambda r:r[1] in ('Diyarbakır','Elazığ','Şanlıurfa')),('İstanbul/Bursa/Kocaeli',lambda r:r[1] in ('İstanbul','Bursa','Kocaeli')),('Adana/İzmir/Antalya/Ankara',lambda r:r[1] in ('Adana','İzmir','Antalya','Ankara'))):
        S=[r for r in R if fn(r)]
        if len(S)<15: continue
        ps=np.array([x[0] for r in S for x in r[3]]); ys=np.array([float(x[2]) for r in S for x in r[3]]); sa,sb=slope(ps,ys)
        O.append(f'| {gad} | {len(S)} | {ps.mean()/ys.mean():.2f} | {sb:.2f} | {ll_race(S):.3f} |')
    O.append('')
open(os.path.join(K,'veri','v9_kalibrasyon.md'),'w',encoding='utf-8').write('\n'.join(O)+'\n'); print('\n'.join(O))
