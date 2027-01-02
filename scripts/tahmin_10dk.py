"""Koşudan ~10 dk önce TAHMİN (tüm koşular için). Kullanım: tahmin_10dk.py <YYYY-AA-GG> <hipodrom> <koşu_no>   (agf_plan.py, −10 dk görüntüsünden sonra çağırır)
Kol: BİRLEŞİK_10 = −10 dk piyasa (AGF; yoksa ganyan^1,05) + b*baş-başa skoru (b=0,5), koşmaz atlar çıkarılır. Aynı kayıtta karşılaştırma kolları: piyasa_10 (yalnızca piyasa), v9 AGF'li, v9 AGF'siz (dondurulmuş sabah tahminleri).
Girdiler (yalnızca okur): son eBayi görüntüsü, veri/tahminler/<tarih>_<hip>[_agfsiz].json, veri/at_gecmisi (baş-başa, <tarih>'ten önce), veri/plan/<tarih>.json.
Çıktı: veri/tahminler_10dk/<tarih>.json içine bu koşu EKLENİR (bir koşu bir kez; üzerine yazılmaz) ve veri/tahminler_10dk/<tarih>.md. Puanlama: puan_10dk.py. Ağırlıklar ayarlanmadı (BİRLEŞİK testindeki gibi)."""
import os,sys,json,glob,gzip,csv,io,re,math,datetime,collections
import numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import kosu_tipi   # -I ile script dizini sys.path'te olmaz
K=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
gun,hip,kno=sys.argv[1:4]; B_H2H=0.5; K_GANYAN=1.05
TR=datetime.timezone(datetime.timedelta(hours=3))
ak=lambda s:re.sub(r'\W','',str(s).upper())
def f(v):
    try: return float(str(v).replace(',','.'))
    except Exception: return None
def yukle(p):
    try: return json.load(open(p,encoding='utf-8'))
    except Exception: return None
od=os.path.join(K,'veri','tahminler_10dk'); os.makedirs(od,exist_ok=True); yol=os.path.join(od,f'{gun}.json')
stage=int(sys.argv[4]) if len(sys.argv)>4 else None
if stage is not None:
    if stage not in (60,30,10,5,1): sys.exit('Geçersiz dakika')
    yol=os.path.join(K,'veri','agf_kayit',gun,'ara.json')
D=yukle(yol) or {'tarih':gun,'surum':'tahmin_10dk_v1','ayarlar':{'b_h2h':B_H2H,'k_ganyan':K_GANYAN},'kosular':{}}
anah=f'{hip}|{kno}'
if stage:
    anah+=f'|{stage}'
    D['surum']='ara_v1'
if anah in D['kosular']: sys.exit('bu koşu için tahmin zaten kayıtlı')
plan=yukle(os.path.join(K,'veri','plan',f'{gun}.json')) or {'kosular':{}}
saat=plan['kosular'].get(hip,{}).get(kno)
eb=sorted(glob.glob(os.path.join(K,'veri','agf_kayit',gun,f'{hip}_[0-9][0-9][0-9][0-9]UTC_ebayi.json')))
if not saat or not eb: sys.exit('koşu saati ya da eBayi görüntüsü yok')
if stage:
    # Yalnız hedef saatte veya öncesinde kaydedilmiş görüntü.
    cutoff=datetime.datetime.fromisoformat(gun+'T'+saat).replace(tzinfo=TR)-datetime.timedelta(minutes=stage)
    limit=cutoff.astimezone(datetime.timezone.utc).strftime('%H%M')
    eb=[path for path in eb if os.path.basename(path)[len(hip)+1:len(hip)+5]<=limit]
    if not eb or not cutoff<=datetime.datetime.now(TR)<cutoff+datetime.timedelta(minutes=min(stage,5)):
        sys.exit('Ara tahmin penceresi dışında')
E=yukle(eb[-1]).get(kno) or {}
if not E: sys.exit('bu koşu için eBayi verisi yok')
b=os.path.basename(eb[-1])[len(hip)+1:len(hip)+5]; gor=datetime.datetime.fromisoformat(gun).replace(hour=int(b[:2]),minute=int(b[2:]),tzinfo=datetime.timezone.utc)
kos=datetime.datetime.fromisoformat(gun).replace(hour=int(saat[:2]),minute=int(saat[3:]),tzinfo=TR); once=int((kos-gor).total_seconds()//60)
if stage and once-stage>30: sys.exit('Eski piyasa kaydı')
atlar=[a for a,v in E.items() if not v[3]]
if len(atlar)<2: sys.exit('at sayısı yetersiz')
agf=[];gan=[]
for a in atlar:
    v=E[a]; x=[y for y in (f(v[0]),f(v[1])) if y is not None and y>0]; agf.append(sum(x)/len(x) if x else 0.0); gan.append(f(v[2]))
def softmax(u):
    u=np.array(u,float); u=u-u.max(); e=np.exp(u); return e/e.sum()
if sum(agf)>0 and sum(1 for x in agf if x>0)>=0.7*len(agf): pm=softmax(np.log(np.maximum(agf,0.05))); kaynak='AGF'
else:
    g=[x if (x and 1<x<500) else 500.0 for x in gan]; pm=softmax(K_GANYAN*np.log(1/np.array(g))); kaynak='ganyan'
# baş-başa (gün'den önceki geçmiş)
H=collections.defaultdict(lambda:[0,0]); R=collections.defaultdict(list)
for fn in sorted(glob.glob(os.path.join(K,'veri','at_gecmisi','202[4-9]','*.csv.gz'))):
    if os.path.basename(fn)[:10]>=gun: continue
    for r in csv.DictReader(io.TextIOWrapper(gzip.open(fn),encoding='utf-8')): R[(r['tarih'],r['hip'],r['kosu'])].append(r)
for key in R:
    pos={ak(r['at']):int(r['sonuc']) for r in R[key] if r['sonuc'].strip().isdigit()}; ks=list(pos)
    for a in ks:
        for c in ks:
            if a!=c: H[(a,c)][1]+=1; H[(a,c)][0]+=pos[a]<pos[c]
# --- koşul tercihleri: atın kendisi ve babası (yavruları) hangi mesafe/pist/çeşitte iyi (kapanış ganyanına göre piyasa-düzeltmeli A/E)
def _band(m):
    try: m=int(m)
    except Exception: return '?'
    return '≤1200' if m<=1200 else '1300-1400' if m<=1400 else '1500-1700' if m<=1700 else '1800-2100' if m<=2100 else '2200+'
HS=collections.defaultdict(lambda:[0,0,0]); SS=collections.defaultdict(lambda:[0,0.0,0,0.0]); SA=collections.defaultdict(lambda:[0,0.0,0,0.0]); BABA={}; ABABA={}
for key,rs0 in R.items():
    gg=[f(r['ganyan']) for r in rs0]; ok=len(rs0)>=5 and not any(x is None or x<=1 for x in gg) and sum(r['sonuc'].strip()=='1' for r in rs0)==1
    if ok: iv=[1/x for x in gg]; sv=sum(iv)
    for i,r in enumerate(rs0):
        hk=ak(r['at']); bb=(r['baba'] or '').upper().strip()
        if bb: BABA[hk]=bb
        ab=(r['annebaba'] or '').upper().strip()
        if ab: ABABA[hk]=ab
        if not r['sonuc'].strip().isdigit(): continue
        dims=(('mesafe',_band(r['mesafe'])),('pist',r['pist'] or '?'),('aile',kosu_tipi.aile(kosu_tipi.tur(r['tur'] or ''))),('hip',r['hip']))
        pos=int(r['sonuc'])
        for d in dims:
            h=HS[(hk,)+d]; h[0]+=1; h[1]+=pos==1; h[2]+=pos<=3
            if ok and bb:
                p=iv[i]/sv; t=SS[(bb,)+d]; t[0]+=1; t[1]+=p; t[2]+=pos==1; t[3]+=p*(1-p)
            if ok and ab and d[0]=='mesafe':
                p=iv[i]/sv; t=SA[(ab,)+d]; t[0]+=1; t[1]+=p; t[2]+=pos==1; t[3]+=p*(1-p)
_bk=None
for _k in (yukle(os.path.join(K,'veri','tahminler',f'{gun}_{hip}.json')) or []):
    if str(_k['kosu'])==kno: _bk=_k.get('baslik','')
_ti=kosu_tipi.sinif(_bk) if _bk else {}
_dd=(('mesafe',_band(_ti.get('mesafe',''))),('pist',_ti.get('pist','?')),('aile',_ti.get('aile','?')),('hip',hip))
def tercih(ad):
    hk=ak(ad); bb=BABA.get(hk); o={'baba':bb}
    for d,v in _dd:
        h=HS.get((hk,d,v)); o['kendi_'+d]={'n':h[0],'birinci':h[1],'ilk3':h[2]} if h else {'n':0}
        t=SS.get((bb,d,v)) if bb else None
        if t and t[0]>=30: o['baba_'+d]={'n':t[0],'birinci':t[2],'ae':round(t[2]/max(t[1],1e-9),2),'z':round((t[2]-t[1])/max(t[3],1e-9)**0.5,1)}
    # tüm mesafe bantları: atın kendisi ve babası hangi mesafeyi seviyor
    B5=('≤1200','1300-1400','1500-1700','1800-2100','2200+'); kh={}; bh={}
    for b in B5:
        h=HS.get((hk,'mesafe',b)); kh[b]=[h[0],h[1],h[2]] if h else [0,0,0]
        t=SS.get((bb,'mesafe',b)) if bb else None
        if t and t[0]>=30: bh[b]=[t[0],t[2],round(t[2]/max(t[1],1e-9),2),round((t[2]-t[1])/max(t[3],1e-9)**0.5,1)]
    ab=ABABA.get(hk); ah={}
    for b in B5:
        t=SA.get((ab,'mesafe',b)) if ab else None
        if t and t[0]>=30: ah[b]=[t[0],t[2],round(t[2]/max(t[1],1e-9),2),round((t[2]-t[1])/max(t[3],1e-9)**0.5,1)]
    o['annebaba']=ab; o['annebaba_mesafe_hepsi']=ah
    o['kendi_mesafe_hepsi']=kh; o['baba_mesafe_hepsi']=bh
    # 🎯 işareti (bilgi amaçlı; mesafe_profil_testi.py ile aynı tanım): atın bu bantta ≥4 koşusu, ilk-3 oranı ≥%50 ve genel orandan ≥15 puan iyi (uyumlu), babası bu bantta büzülmüş log(A/E) ≥ +0,05
    n_all=sum(v[0] for v in kh.values()); t_all=sum(v[2] for v in kh.values()); nb,wb,tb=kh.get(_dd[0][1],[0,0,0])
    uy=None
    if n_all>=4 and nb>=4:
        ra=t_all/n_all; uy='uyumlu' if (tb/nb>=0.5 and tb/nb-ra>=0.15) else ('uyumsuz' if tb==0 else None)
    tt=SS.get((bb,'mesafe',_dd[0][1])) if bb else None
    la=math.log((tt[2]+5)/(tt[1]+5)) if tt and tt[0]>=30 else None
    o['mesafe_uyum']=uy; o['baba_log_ae']=None if la is None else round(la,3); o['hedef']=bool(uy=='uyumlu' and la is not None and la>=0.05)
    o['baslik']=dict(_dd); return o
ks=[ak(a) for a in atlar]; sk=[]
for i,a in enumerate(ks):
    t=0.0
    for j,c in enumerate(ks):
        if i!=j:
            w,m=H[(a,c)]
            if m>0: t+=(2*w-m)/(m+1)
    sk.append(t/max(len(ks)-1,1))
sk=np.array(sk); pc=softmax(np.log(pm)+B_H2H*sk)
# hipodrom sicili çarpanı (27.11, kullanıcı onayı): bu hipodromda >=3 start; galibiyet oranı >=%30 ×1,08; ilk 3 oranı >=%50 ×1,12; hiç galibiyet yok ×0,93 (hipodrom_galibi_testi.py / gozden_kacan_ozellik.py). Veri yoksa çarpan 1.
try: _SJ=json.load(open(os.path.join(K,'veri','hipodrom_sicil',f'{gun}.json'),encoding='utf-8')).get(hip,{})
except Exception: _SJ={}
try: _MJ=json.load(open(os.path.join(K,'veri','hipodrom_sicil',f'{gun}_mesafe.json'),encoding='utf-8')).get(hip,{})
except Exception: _MJ={}
def _sic(ad):
    st,gl,t3=_SJ.get(ad,[0,0,0]); f=1.0
    if st>=3:
        if gl==0: f=0.93
        else:
            if gl/st>=0.30: f=1.08
            if t3/st>=0.5: f=max(f,1.12)
    return st,gl,t3,f
_SC=np.array([_sic(a)[3] for a in atlar])   # eski HS çarpanı yalnız karşılaştırma için; 29.11'den itibaren birleşik eğitilmiş ağırlıklar (aşağıda) uygulanır
# mesafe sicili (MS) ve apranti/handikap ağırlığı (AP) çarpanları (28.11, kullanıcı onayı; birlesik_carpan_testi.py: HS+MS+AP iki yarıda da log-kaybı iyileştirir, zemin geçişi (ZG) iyileştirmez, uygulanmadı). Veri yoksa çarpan 1.
try: _AJ=(json.load(open(os.path.join(K,'veri','hipodrom_sicil',f'{gun}_analiz.json'),encoding='utf-8')).get(hip,{}) or {}).get(str(kno)) or {}
except Exception: _AJ={}
def _st(L): return len(L),sum(1 for x in L if x==1)
def _ms(ad,p):
    d=_MJ.get(ad)
    if not d: return 1.0
    yak,uz,ks=d.get('bugun') or [0,0,0],d.get('uzun') or [0,0,0],d.get('kisa') or [0,0,0]; m=d.get('mesafe') or 0
    if not m: return 1.0   # bugünkü mesafe bilinmiyorsa (program satırı okunamadı) 'hiç koşmamış' sayma
    x=1.0
    if yak[0]>=3 and yak[1]/yak[0]>=.30: x=1.06
    elif yak[0]>=3 and yak[2]/yak[0]>=.50: x=1.04
    if p<.10:
        if yak[0]==0: x*=.87
        elif yak[0]>=3 and yak[1]==0: x*=.92
    if m and m<=1500 and ks[0]>=4 and ks[2]==0: x*=.90
    if m and m<=1500 and ks[0]>=3 and ks[2]/ks[0]>=.5 and x==1.0: x=1.05
    return x
def _ap(ad):
    g=_AJ.get('grup') or {}; a=(_AJ.get('atlar') or {}).get(ad) or {}
    hand=str(g.get('tur','')).lower().startswith('handikap'); ka=g.get('kilo_aralik') or [0,0]; sp=ka[1]-ka[0]; kr=a.get('kilo_sira') or 99
    if a.get('apranti') and hand and sp>=8 and kr<=3: return .85
    if a.get('apranti') and hand: return .94
    return 1.0
# jokey çarpanı (JK, 28.11, kullanıcı onayı "ekle test et"): jokeyin o güne kadarki genel A/E'si (>=200 biniş) >=1,10 ×1,08, <=0,90 ×0,90 (birlesik_carpan_testi.py: tek başına +2,89 ± 0,29, iki yarıda da pozitif). Jokey adı program kısaltmasından 'SOYAD|İLKHARF' anahtarıyla eşlenir (jokey_ae.py); son 1 yılda tek tam ad yoksa ya da tablo yoksa çarpan 1.
try: _JT=json.load(open(os.path.join(K,'veri','jokey_ae','jokey_ae.json'),encoding='utf-8'))
except Exception: _JT={'jokeyler':{},'anahtar':{}}
def _jk(ad):
    jk=((_AJ.get('atlar') or {}).get(ad) or {}).get('jokey')
    if not jk: return 1.0
    t=re.sub(r'\bAP\b','',jk.upper().replace('.',' ')).split()
    if not t: return 1.0
    ns=_JT['anahtar'].get(f'{t[-1]}|{t[0][0]}',[])
    if len(ns)!=1: return 1.0
    d=_JT['jokeyler'].get(ns[0])
    if not d or d['n']<200 or not d.get('ae'): return 1.0
    return 1.08 if d['ae']>=1.10 else 0.90 if d['ae']<=0.90 else 1.0
_JK=np.array([_jk(a) for a in atlar])
_MS=np.array([_ms(a,float(pm[i])) for i,a in enumerate(atlar)]); _AP=np.array([_ap(a) for a in atlar])   # eski sabit çarpanlar (karşılaştırma)
# 29.11 çarpan eğitimi (kullanıcı onayı "ikisi bir"): 17 özellik, ağırlıklar veri/carpan_agirliklar.json 'canli_agirlik' (carpan_egit.py, 2022–2026 tüm veri; sınamada 2025–26: sabit çarpanlar +5,70, eğitilmiş 18 özellik +8,54 ×1000 log-kayıp farkı).
# Özellik tanımları carpan_egit.py ile aynı. Veri yoksa özellik 0. skor = log(piyasa)+0,5 h2h + sum b x
try:
    _CW=json.load(open(os.path.join(K,'veri','carpan_agirliklar.json'),encoding='utf-8'))['canli_agirlik']; _WB=dict(zip(_CW['ozellik'],_CW['b']))
except Exception: _WB=None
def _sl(ad,sozluk,n_min,k):
    d=sozluk.get(ad)
    return math.log((d['w']+k)/(d['e']+k)) if d and d['n']>=n_min and d['e']+k>0 else 0.0
def _anah(n):
    t=re.sub(r'\bAP\b','',(n or '').upper().replace('.',' ')).split()
    return f'{t[-1]}|{t[0][0]}' if t else None
def _ozellik(ad,p):
    f={k:0.0 for k in _WB}
    st_,gl,t3=_SJ.get(ad,[0,0,0])
    if st_>=3: f['hs_win30']=float(gl/st_>=.30); f['hs_top50']=float(t3/st_>=.5); f['hs_nowin']=float(gl==0)
    d=_MJ.get(ad) or {}; m=d.get('mesafe') or 0
    if m:
        yak=d.get('bugun') or [0,0,0]; ks=d.get('kisa') or [0,0,0]
        w30=yak[0]>=3 and yak[1]/yak[0]>=.30; t50=yak[0]>=3 and yak[2]/yak[0]>=.50
        f['ms_win30']=float(w30); f['ms_top50_only']=float(t50 and not w30); f['ms_nodist_long']=float(p<.10 and yak[0]==0); f['ms_nowin_long']=float(p<.10 and yak[0]>=3 and yak[1]==0)
        f['ms_kisa_kotu']=float(m<=1500 and ks[0]>=4 and ks[2]==0); f['ms_kisa_iyi']=float(m<=1500 and ks[0]>=3 and ks[2]/ks[0]>=.5)
    g=_AJ.get('grup') or {}; a=(_AJ.get('atlar') or {}).get(ad) or {}
    hand=str(g.get('tur','')).lower().startswith('handikap'); ka=g.get('kilo_aralik') or [0,0]; sp=ka[1]-ka[0]; kr=a.get('kilo_sira') or 99
    if a.get('apranti') and hand:
        if sp>=8 and kr<=3: f['ap_agir']=1.0
        else: f['ap_hand']=1.0
    ns=_JT['anahtar'].get(_anah(a.get('jokey')),[]) if a.get('jokey') else []
    if len(ns)==1:
        dj=_JT['jokeyler'].get(ns[0])
        if dj and dj.get('ae') and dj['n']>=200: f['jk_hi']=float(dj['ae']>=1.10); f['jk_lo']=float(dj['ae']<=0.90)
        if dj and dj['n']>=50: f['jk_cont']=math.log((dj['w']+20)/(dj['e']+20))
    if a.get('jokey_degisti') and a.get('onceki_jokey') and 'jup' in f and len(ns)==1:   # jup: yeni jokey genel A/E - önceki jokey genel A/E (29.11 jokey değişimi testi)
        dn_=_JT['jokeyler'].get(ns[0]); do_=_JT['jokeyler'].get((a['onceki_jokey'] or '').strip())
        if dn_ and do_ and dn_['n']>=50 and do_['n']>=50 and dn_.get('ae') and do_.get('ae'): f['jup']=max(-1.0,min(1.0,dn_['ae']-do_['ae']))
    na=_JT.get('antrenor_anahtar',{}).get(_anah(a.get('antrenor')),[]) if a.get('antrenor') else []
    if len(na)==1: f['ant_cont']=_sl(na[0],_JT.get('antrenorler',{}),50,20)
    if a.get('sahip'): f['sahip_cont']=_sl((a['sahip'] or '').strip(),_JT.get('sahipler',{}),50,20)
    f['at_cont']=_sl(ad,_JT.get('atlar',{}),3,0.5)
    # 29.11: v9 tarzı özellikler (HP farkı/sırası, kilo farkı, kulvar) ve KGS grupları (carpan_egit.py ile aynı tanım)
    at_=(_AJ.get('atlar') or {}).values(); nh=[x for x in at_ if x.get('hp')]; nk=[x for x in at_ if x.get('kilo')]
    if 'hp_rank' in f: f['hp_rank']=0.5
    if a.get('hp') and a.get('hp_fark_ort') is not None and len(nh)>2:
        f['hp_z']=a['hp_fark_ort']/10.0; f['hp_rank']=((a.get('hp_sira') or 1)-1)/len(nh)
    if a.get('kilo') and ka[1] and len(nk)>2: f['kilo_fark']=(a['kilo']-ka[1])/5.0
    try: kul=float(a.get('kulvar') or 0)
    except Exception: kul=0.0
    f['kulvar_ic']=float(0<kul<=3); f['kulvar_no']=kul/10.0
    if a.get('onceki_start')==0: f['kgs_ilk']=1.0
    else:
        try:
            kg=int(a.get('kgs')); f['kgs_14']=float(0<=kg<=14); f['kgs_29_60']=float(29<=kg<=60); f['kgs_61_120']=float(61<=kg<=120); f['kgs_120p']=float(kg>120)
        except Exception: pass
    return {k:v for k,v in f.items() if k in _WB}
if _WB:
    _FE=[_ozellik(a,float(pm[i])) for i,a in enumerate(atlar)]
    _LW=np.array([sum(_WB[k]*v for k,v in f_.items()) for f_ in _FE])
    pc=pc*np.exp(_LW); pc=pc/pc.sum()
    _grp=lambda pre:np.array([math.exp(sum(_WB[k]*v for k,v in f_.items() if k.startswith(pre))) for f_ in _FE])
    _SC=_grp('hs_'); _MS=_grp('ms_'); _AP=_grp('ap_'); _JK=_grp('jk_'); _ANT=_grp('ant_'); _SAH=_grp('sahip_'); _AT=_grp('at_')
else:
    _SC=np.array([_sic(a)[3] for a in atlar]); pc=pc*_SC*_MS*_AP*_JK; pc=pc/pc.sum(); _ANT=_SAH=_AT=np.ones(len(atlar))
def kol(p):
    A=yukle(p)
    if not A: return None
    for k in A:
        if str(k['kosu'])==kno:
            d={ak(a['ad']):a['p'] for a in k['atlar']}; v=np.array([d.get(x,0.0) for x in ks],float); return v/v.sum() if v.sum()>0 else None
    return None
p9=kol(os.path.join(K,'veri','tahminler',f'{gun}_{hip}.json')); p9s=kol(os.path.join(K,'veri','tahminler',f'{gun}_{hip}_agfsiz.json'))
def piyasa_hareketi(pc,paths,no,names,p9):
    values=[]
    for path in paths:
        data=(yukle(path) or {}).get(no) or {}
        if not all(n in data for n in names):
            continue
        v=[]
        for name in names:
            odds=[f(x) for x in data[name][:2]]
            valid=[x for x in odds if x is not None and x>0 and math.isfinite(x)]
            if not valid:
                break
            v.append(sum(valid)/len(valid))
        if len(v)==len(names):
            values.append(np.log(np.array(v)/sum(v)))
    if len(values)<3:
        return pc
    step=np.clip(values[-1]-np.mean(values[:-1],axis=0),-1,1)
    moved=pc*np.exp(step)
    trend=.5*pc+.5*moved/moved.sum()
    # Eksik sabah kolunda başlangıç olasılıklarına dön.
    morning=p9 if p9 is not None and np.all(np.isfinite(p9)) else pc
    return .9*trend+.1*morning

if kaynak=='AGF':
    pc=piyasa_hareketi(pc,eb,kno,atlar,p9)

def agf_sira_duzelt(pc, pm):
    """Tahmin anındaki AGF ile sıralamayı güncelle, ilk üç kümesini koru."""
    if not (np.isfinite(pm).all() and np.isfinite(pc).all()) or min(pm)<=0 or min(pc)<=0:
        return pc
    spread=pm.std()
    if spread<1e-9:
        return pc
    old=np.argsort(-pc)[:3]
    # Yalnız mevcut ilk üçe ait olasılık kütlesini yeniden dağıt.
    candidate=pc.copy()
    weights=pc[old]*np.exp(0.1*(pm[old]-pm.mean())/spread)
    candidate[old]=weights*(pc[old].sum()/weights.sum())
    new=np.argsort(-candidate)[:3]
    if set(old)!=set(new) or np.array_equal(old,new):
        return pc
    # Yuvarlanmış kullanıcı çıktısında da aynı sıra görünmeli.
    if not np.array_equal(np.argsort(-np.array([round(float(p),4) for p in candidate]),kind='stable')[:3],new):
        return pc
    return candidate

def agf_egilim_duzelt(pc, pm, paths, no, names):
    """Aynı yarışta, mevcut AGF anına kadar Theil–Sen ve kuantil eğimlerini kullan."""
    points = {}
    for path in paths:
        stamp = re.search(r'_(\d{2})(\d{2})UTC_ebayi[.]json$', os.path.basename(path))
        if not stamp:
            continue
        snapshot = yukle(path)
        if not isinstance(snapshot, dict):
            continue
        race = snapshot.get(no) or {}
        if not isinstance(race, dict):
            continue
        values = []
        for name in names:
            row = race.get(name)
            if not isinstance(row, list) or len(row)<2:
                break
            shares = [f(a) for a in row[:2]]
            valid = [x for x in shares if x and x>0 and math.isfinite(x)]
            if not valid:
                break
            values.append(sum(valid)/len(valid))
        if len(values)==len(names):
            points[int(stamp[1])*60+int(stamp[2])] = np.array(values)/sum(values)
    if len(points)<2:
        return pc
    times = np.array(sorted(points))
    values = np.array([points[t] for t in times])
    if np.max(abs(values[-1]-pm))>0.0001:
        return pc
    adjusted = _agf_theil_sen(pc, times, values)
    return agf_kuantil_duzelt(adjusted, times, values)

def _agf_q75_exact(t, y):
    # En iyi doğru en az bir gözlemden geçer. Her sabit noktada
    # eğim için ağırlıklı kuantili bul ve toplam kaybı karşılaştır.
    best = (float('inf'), 0.)
    for ti, yi in zip(t, y):
        dx = t-ti
        keep = dx != 0
        slopes = (y[keep]-yi)/dx[keep]
        order = np.argsort(slopes)
        target = np.maximum(.75*dx, -.25*dx).sum()
        index = np.searchsorted(np.cumsum(abs(dx[keep][order])), target)
        slope = slopes[order[index]]
        err = y-yi-slope*dx
        best = min(best, (np.maximum(.75*err, -.25*err).sum(), slope))
    return best[1]

def _agf_q75(times, values):
    # Tüm atlar için aynı zaman ekseninde yinelemeli ağırlıklı en küçük kareler.
    t = (times-times[-1])/(times[-1]-times[0])
    design = np.column_stack((np.ones(len(t)), t))
    y = values.T
    beta = np.ones((len(y), 2))
    weights = np.ones_like(y)
    active = np.arange(len(y))
    for _ in range(1500):
        weighted = design.T * weights[active, None, :]
        inv = np.linalg.pinv(weighted @ design)
        fit = (inv @ (weighted @ y[active, :, None]))[:, :, 0]
        done = np.max(abs(fit-beta[active]), axis=1) <= 1e-6
        beta[active] = fit
        active = active[~done]
        if not len(active):
            break
        residual = y[active]-beta[active] @ design.T
        weights[active] = 1/(np.maximum(abs(residual), 1e-6)*np.where(residual<0, .75, .25))
    for i in active:
        beta[i,1] = _agf_q75_exact(t, y[i])
    return beta[:,1]

def agf_kuantil_duzelt(pc, times, values):
    """Yalnız ilk üç atın sırasını değiştir, puan dağılımını koru."""
    if len(times)<3 or len(pc)<2:
        return pc
    try:
        slopes = _agf_q75(times, values)
    except np.linalg.LinAlgError:
        return pc
    if not np.isfinite(slopes).all() or slopes.std()<=1e-9:
        return pc
    top = np.argsort(-pc)[:3]
    score = pc[top]*np.exp(.10*(slopes[top]-slopes.mean())/slopes.std())
    order = top[np.argsort(-score, kind='stable')]
    if np.array_equal(order, top):
        return pc
    updated = pc.copy()
    updated[order] = pc[top]
    rounded = np.array([round(float(x),4) for x in updated])
    if not np.array_equal(np.argsort(-updated)[:3], order):
        return pc
    if not np.array_equal(np.argsort(-rounded, kind='stable')[:3], order):
        return pc
    return updated

def _agf_theil_sen(pc, times, values):
    i,j = np.triu_indices(len(times),1)
    slope = np.median((values[j]-values[i])/(times[j]-times[i])[:,None],axis=0)
    if slope.std()<1e-9 or not np.isfinite(slope).all():
        return pc
    first = int(np.argmax(pc))
    other = np.arange(len(pc))!=first
    weights = pc[other]*np.exp(.1*((slope-slope.mean())/slope.std())[other])
    if weights.sum()<=0:
        return pc
    new = pc.copy()
    new[other] = weights*(pc[other].sum()/weights.sum())
    rounded = np.array([round(float(p),4) for p in new])
    if np.argsort(-new)[0]!=first or np.argmax(rounded)!=first:
        return pc
    return new

if kaynak=='AGF' and once>0 and all(x>0 for x in agf):
    pc=agf_sira_duzelt(pc,pm)
    pc=agf_egilim_duzelt(pc,pm,eb,kno,atlar)
sira=np.argsort(-pc)
# sürpriz riski: piyasada %10 altı atların toplam payı. Terzil eşikleri 17.873 geçmiş koşudan (2024+, kapanış ganyanı): <=0,198 düşük, <=0,31 orta, üstü yüksek.
# Geçmişte kazananın ilk K piyasa atında olma oranı: düşük risk K3 %77, orta K4 %81, yüksek K5 %76 (K3 yalnızca %60) -> liste uzunluğu 3/4/5 (iki yarıda tutarlı: yüksek riskte K5 %76 / %76).
p_sur=float(pm[pm<0.10].sum()); risk_ps='yüksek' if p_sur>0.31 else 'orta' if p_sur>0.198 else 'düşük'
# 28.11 kullanıcı kuralı: iki ölçüden RİSKLİ olanı al (piyasa ölçüsü + v2 modeli `veri/kosu_riski/<gün>.json`); v2 yoksa yalnızca piyasa ölçüsü
try: _v2=(json.load(open(os.path.join(K,'veri','kosu_riski',f'{gun}.json'),encoding='utf-8')).get(f'{hip}|{kno}') or {}).get('sinif_v2')
except Exception: _v2=None
_SR={'düşük':0,'orta':1,'yüksek':2}; risk=max([x for x in (risk_ps,_v2) if x],key=lambda x:_SR[x]); KL={'düşük':3,'orta':4,'yüksek':5}[risk]
# 29.11 dinamik liste uzunluğu (kullanıcı onayı, egitim_4_8.py bölüm 6: %80 kapsama hedefi): düşük riskte 9+ at 4; yüksek riskte 12–14 at 6, 15+ at 7
if risk=='düşük' and len(atlar)>=9: KL=4
if risk=='yüksek': KL=7 if len(atlar)>=15 else 6 if len(atlar)>=12 else 5
KL=min(KL,len(atlar))
_b=''
for _k in (yukle(os.path.join(K,'veri','tahminler',f'{gun}_{hip}.json')) or []):
    if str(_k['kosu'])==kno: _b=_k.get('baslik','')
D['kosular'][anah]={'tip':kosu_tipi.sinif(_b) if _b else None,'hip':hip,'kosu':int(kno),'saat':saat,'olusturma_tr':datetime.datetime.now(TR).isoformat(timespec='seconds'),'goruntu_utc':b,'goruntu_koşuya_dk':once,'piyasa_kaynak':kaynak,
  'secim_1':atlar[sira[0]],'secim_ilk3':[atlar[i] for i in sira[:3]],'surpriz_riski':risk,'risk_piyasa':risk_ps,'risk_v2':_v2,'surpriz_p':round(p_sur,3),'liste_uzunlugu':KL,'secim_liste':[atlar[i] for i in sira[:KL]],'guven':'net' if pc.max()>=0.40 else 'orta' if pc.max()>=0.28 else 'düşük',
  'atlar':[{'ad':atlar[i],'p_birlesik10':round(float(pc[i]),4),'p_piyasa10':round(float(pm[i]),4),'p_v9_agfli':None if p9 is None else round(float(p9[i]),4),'p_v9_agfsiz':None if p9s is None else round(float(p9s[i]),4),'h2h':round(float(sk[i]),3),'tercih':tercih(atlar[i]),'sicil':list(_sic(atlar[i])[:3]),'sicil_carpan':round(float(_SC[i]),3),'mesafe_sicil':_MJ.get(atlar[i]),'mesafe_carpan':round(float(_MS[i]),3),'apranti_carpan':round(float(_AP[i]),3),'jokey_carpan':round(float(_JK[i]),3),'antrenor_carpan':round(float(_ANT[i]),3),'sahip_carpan':round(float(_SAH[i]),3),'at_carpan':round(float(_AT[i]),3)} for i in range(len(atlar))]}
if stage:
    if datetime.datetime.now(TR)>=kos: sys.exit('Koşu başladı')
    D['kosular'][anah]={'created':D['kosular'][anah]['olusturma_tr'],'clock':gor.astimezone(TR).strftime('%H:%M'),
                        'values':[[atlar[i],round(float(pc[i]),5)] for i in sira]}
    with open(yol+'.tmp','w',encoding='utf-8') as out:
        json.dump(D,out,ensure_ascii=False,allow_nan=False)
    os.replace(yol+'.tmp',yol)
    sys.exit(0)
json.dump(D,open(yol,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
L=[f'# −10 dk tahminleri — {gun}','','| Koşu | Saat | Liste (BİRLEŞİK_10; açık koşu riskine göre 3/4/5 at) | Risk | Güven | Piyasa favorisi | Görüntü (koşuya dk) |','|---|---|---|---|---|---|---|']
for k,v in sorted(D['kosular'].items(),key=lambda kv:(kv[1]['saat'],kv[1]['hip'])):
    pf=max(v['atlar'],key=lambda a:a['p_piyasa10'])['ad']
    L.append(f"| {v['hip']} {v['kosu']} | {v['saat']} | {' · '.join(x[:14] for x in v['secim_liste'])} | {v['surpriz_riski']} (%{100*v['surpriz_p']:.0f}) | {v['guven']} | {pf[:14]} | {v['goruntu_koşuya_dk']} |")
open(os.path.join(od,f'{gun}.md'),'w',encoding='utf-8').write('\n'.join(L)+'\n'); print(anah,'→',atlar[sira[0]],f'%{100*pc[sira[0]]:.0f}',kaynak,f'(görüntü koşuya {once} dk)')
