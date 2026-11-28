"""Jokey A/E tablosu (28.11, kullanıcı onayı "ekle test et"): her jokeyin bugüne kadarki biniş sayısı, kazanma sayısı ve kapanış ganyanından normalize beklenen kazanma (e). A/E = w/e.
Kullanım: jokey_ae.py [YYYY-AA-GG sınır tarihi, varsayılan bugün] -> veri/jokey_ae/jokey_ae.json
Anahtar 'SOYAD|İLKHARF' (program 'M.UYAR AP' ile sonuç 'MERT UYAR' aynı jokey; hipodrom_sicil._jk_key ile aynı kural). 'hipodrom': tam ad -> hipodrom -> {n,w,e} (>=20 biniş), analiz listesi bölüm 16 için. Anahtar -> son 1 yılda >=10 binişi olan tam adlar; tek ad varsa o jokeyin tablosu kullanılır, birden çok ad varsa belirsiz (tahmin_10dk çarpan 1 uygular).
Kaynak: veri/at_gecmisi 2020+ (>=5 at, ganyan tam, tek kazanan), yalnızca sınır tarihinden ÖNCEKİ koşular. birlesik_carpan_testi.py ile aynı tanım. Yalnızca okur."""
import os,sys,re,glob,gzip,csv,io,json,collections,datetime
K=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SINIR=sys.argv[1] if len(sys.argv)>1 else datetime.date.today().isoformat()
def f(v):
    try: return float(str(v).replace(',','.'))
    except Exception: return None
def anahtar(n):
    t=re.sub(r'\bAP\b','',n.upper().replace('.',' ')).split()
    return f'{t[-1]}|{t[0][0]}' if t else None
R=collections.defaultdict(list)
for fn in sorted(glob.glob(os.path.join(K,'veri','at_gecmisi','*','*.csv.gz'))):
    for r in csv.DictReader(io.TextIOWrapper(gzip.open(fn),encoding='utf-8')):
        if r['tarih']<SINIR: R[(r['tarih'],r['hip'],r['kosu'])].append(r)
T={}; SON={}; AKT=collections.Counter(); TH={}
BIR_YIL=(datetime.date.fromisoformat(SINIR)-datetime.timedelta(days=365)).isoformat()
for key,rs in R.items():
    g=[f(r['ganyan']) for r in rs]
    if len(rs)<5 or any(x is None or x<=1 for x in g) or sum(r['sonuc'].strip()=='1' for r in rs)!=1: continue
    sv=sum(1/x for x in g)
    for r,x in zip(rs,g):
        j=(r['jokey'] or '').strip()
        if not anahtar(j): continue
        a=T.setdefault(j,[0,0,0.0]); a[0]+=1; a[1]+=(r['sonuc'].strip()=='1'); a[2]+=(1/x)/sv
        h=TH.setdefault((j,key[1]),[0,0,0.0]); h[0]+=1; h[1]+=(r['sonuc'].strip()=='1'); h[2]+=(1/x)/sv
        if key[0]>=BIR_YIL: AKT[j]+=1
J={j:{'n':a[0],'w':a[1],'e':round(a[2],3),'ae':round(a[1]/a[2],3) if a[2]>0 else None} for j,a in T.items() if a[0]>=50}
AN=collections.defaultdict(list)
for j,n in AKT.items():
    if n>=10: AN[anahtar(j)].append(j)
od=os.path.join(K,'veri','jokey_ae'); os.makedirs(od,exist_ok=True)
HP={}
for (j,hp),a in TH.items():
    if j in J and a[0]>=20: HP.setdefault(j,{})[hp]={'n':a[0],'w':a[1],'e':round(a[2],3)}
json.dump({'sinir':SINIR,'jokeyler':J,'anahtar':AN,'hipodrom':HP},open(os.path.join(od,'jokey_ae.json'),'w',encoding='utf-8'),ensure_ascii=False)
print(f'jokey_ae: {len(J)} jokey, son 1 yılda aktif anahtar {len(AN)}, belirsiz anahtar {sum(1 for v in AN.values() if len(v)>1)}, sınır {SINIR}')
