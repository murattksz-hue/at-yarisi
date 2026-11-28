"""Birleşik çarpan testi (28.11, kullanıcı onayı "üçünü de yap"): hipodrom sicili (HS), mesafe sicili (MS), apranti/handikap ağırlığı (AP) ve zemin geçişi (ZG) çarpanları, tek tek ve birlikte, piyasa olasılığının ötesinde kazananı daha iyi bulur mu?
Kullanım: birlesik_carpan_testi.py -> veri/birlesik_carpan_testi.md
Ölçü: kazananın log-kaybı (−log p, p = koşu içinde yeniden normalize edilmiş olasılık). Fark = (piyasa − çarpanlı) kayıp; pozitif = çarpan iyileştirir. Veri 2022+ (>=5 at, ganyan tam, tek kazanan), özellikler yalnızca koşudan ÖNCEKİ geçmişten (at_gecmisi 2020+), ikiye bölünmüş (ilk yarı / ikinci yarı) ve ± standart hata (koşu bazında).
Çarpanlar önceden sabit (earlier testlerden, bu betikte eşik ayarı yok). Yalnızca okur; yazar veri/birlesik_carpan_testi.md."""
import os,glob,gzip,csv,io,math,collections,re,json
K=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def f(v):
    try: return float(str(v).replace(',','.'))
    except Exception: return None
TR=str.maketrans('İıŞşĞğÜüÖöÇç','IiSsGgUuOoCc')
norm=lambda s:s.translate(TR).upper().strip()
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
H=collections.defaultdict(list)    # kod -> [(mesafe,sonuc,pist)]
HS=collections.defaultdict(lambda:[0,0,0])   # (kod,hip)
JA=collections.defaultdict(lambda:[0,0,0.0])   # jokey -> n,w,e (yalnızca geçerli koşular, 2020+)
def st(L): return (len(L),sum(1 for x in L if x[1]==1),sum(1 for x in L if x[1] and x[1]<=3))
# çarpanlar (sabit)
def f_hs(a):
    n,w,t=a
    if n<3: return 1.0
    if w==0: return .93
    x=1.0
    if w/n>=.30: x=1.08
    if t/n>=.5: x=max(x,1.12)
    return x
def f_ms(h,m,p):
    yak=st([v for v in h if abs(v[0]-m)<=200]); uz=st([v for v in h if v[0]>=1900]); ks=st([v for v in h if v[0]<=1500]); x=1.0
    if yak[0]>=3 and yak[1]/yak[0]>=.30: x=1.06
    elif yak[0]>=3 and yak[2]/yak[0]>=.50: x=1.04
    if p<.10:
        if yak[0]==0: x*=.87
        elif yak[0]>=3 and yak[1]==0: x*=.92
    if m<=1500 and ks[0]>=4 and ks[2]==0: x*=.90
    if m<=1500 and ks[0]>=3 and ks[2]/ks[0]>=.5 and x==1.0: x=1.05
    return x
def f_ap(ap,hand,sp,kr):
    if ap and hand and sp>=8 and kr<=3: return .85
    if ap and hand: return .94
    return 1.0
def f_jk(a):
    n,w,e=a
    if n<200 or e<=0: return 1.0
    ar=w/e
    return 1.08 if ar>=1.10 else .90 if ar<=0.90 else 1.0
def f_zg(h,pist):
    if len(h)<3 or pist not in ('Çim','Kum'): return 1.0
    ever=any(v[2]==pist for v in h)
    if ever: return 1.0
    return 1.14 if pist=='Çim' else .83
KOMBO=[('piyasa',()),('HS',('hs',)),('MS',('ms',)),('AP',('ap',)),('ZG',('zg',)),('HS+MS',('hs','ms')),('HS+MS+AP',('hs','ms','ap')),('HS+MS+AP+ZG',('hs','ms','ap','zg')),('JK',('jk',)),('HS+MS+AP+JK',('hs','ms','ap','jk'))]
L=collections.defaultdict(list)   # kombo -> [(tarih, kayıp farkı)]
for key in sorted(R):
    rs=R[key]; g=[f(r['ganyan']) for r in rs]
    gecerli=len(rs)>=5 and not any(x is None or x<=1 for x in g) and sum(r['sonuc'].strip()=='1' for r in rs)==1
    if gecerli and key[0]>='2022-01-01':
        sv=sum(1/x for x in g); m=f(rs[0]['mesafe']) or 0; hand=(rs[0]['tur'] or '').lower().startswith('handikap')
        kl=[f(r['kilo']) or 0 for r in rs]; sp=(max(kl)-min(kl)) if all(kl) else 0
        wi=[i for i,r in enumerate(rs) if r['sonuc'].strip()=='1'][0]
        pist=(rs[0]['pist'] or '').strip()
        F={'hs':[],'ms':[],'ap':[],'zg':[],'jk':[]}
        for i,r in enumerate(rs):
            p=(1/g[i])/sv; h=H[r['kod']]
            ap=(AP.get((key[0],norm(key[1]),key[2],norm(r['at']))) or 0)>0
            kr=1+sum(x>kl[i] for x in kl) if kl[i] else 99
            F['hs'].append(f_hs(HS[(r['kod'],key[1])])); F['ms'].append(f_ms(h,m,p)); F['ap'].append(f_ap(ap,hand,sp,kr)); F['zg'].append(f_zg(h,pist)); F['jk'].append(f_jk(JA[(r['jokey'] or '').strip()]))
        base=[(1/x)/sv for x in g]
        for ad,ks in KOMBO:
            q=[base[i]*math.prod(F[k][i] for k in ks) for i in range(len(rs))]; s=sum(q)
            L[ad].append((key[0],-math.log(base[wi])-(-math.log(q[wi]/s))))
    if gecerli:
        sv2=sum(1/x for x in g)
        for r,x in zip(rs,g):
            j=(r['jokey'] or '').strip(); a=JA[j]; a[0]+=1; a[1]+=(r['sonuc'].strip()=='1'); a[2]+=(1/x)/sv2
    for r in rs:
        sn=r['sonuc'].strip(); s=int(sn) if sn.isdigit() else None
        H[r['kod']].append((f(r['mesafe']) or 0,s,(r['pist'] or '').strip()))
        x=HS[(r['kod'],key[1])]; x[0]+=1; x[1]+=(s==1); x[2]+=bool(s and s<=3)
tar=sorted({t for t,_ in L['HS']}); mid=tar[len(tar)//2]
def ms(v):
    n=len(v); m=sum(v)/n; sd=math.sqrt(sum((x-m)**2 for x in v)/(n-1)/n); return m,sd
OUT=['# Birleşik çarpan testi','',f'at_gecmisi 2022–2026, {len(L["HS"]):,} koşu. Fark = piyasa log-kaybı − çarpanlı log-kayıp, koşu başına ortalama (×1000). **Pozitif = çarpan iyileştirir.** Hata payı ±1 SE.','',
     f'Bölme tarihi: {mid}. İki yarıda da pozitif ve |ortalama|>2 SE değilse güvenme.','','| Çarpan seti | Tüm | İlk yarı | İkinci yarı |','|---|---|---|---|']
for ad,_ in KOMBO[1:]:
    cells=[]
    for sel in (lambda t:True,lambda t:t<mid,lambda t:t>=mid):
        v=[d for t,d in L[ad] if sel(t)]; mm,sd=ms(v); cells.append(f'{1000*mm:+.2f} ± {1000*sd:.2f}')
    OUT.append(f'| {ad} | '+' | '.join(cells)+' |')
open(os.path.join(K,'veri','birlesik_carpan_testi.md'),'w',encoding='utf-8').write('\n'.join(OUT)+'\n')
print('\n'.join(OUT))
