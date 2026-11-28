"""Mesafe değişimi testi: atın bir önceki koşusuna göre mesafeyi çok artırması / azaltması, ve "şimdiye kadarki en uzun / en kısa mesafe" piyasanın ötesinde bilgi veriyor mu? Kullanım: mesafe_degisim_testi.py -> veri/mesafe_degisim_testi.md
Özellikler yalnızca koşudan ÖNCEKİ geçmişten (kronolojik, sızıntı yok; at_gecmisi 2020+, değerlendirme 2022+). A/E = kazanma / kapanış ganyanından normalize beklenen; z=(w-e)/sqrt(e).
Gruplar: tüm atlar, uzun atlar (piyasa p<%10), orta (%10-25), favori (>=%25). Yalnızca okur; yazar veri/mesafe_degisim_testi.md."""
import os,glob,gzip,csv,io,math,collections
K=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def f(v):
    try: return float(str(v).replace(',','.'))
    except Exception: return None
R=collections.defaultdict(list)
for fn in sorted(glob.glob(os.path.join(K,'veri','at_gecmisi','*','*.csv.gz'))):
    for r in csv.DictReader(io.TextIOWrapper(gzip.open(fn),encoding='utf-8')): R[(r['tarih'],r['hip'],r['kosu'])].append(r)
ST={}   # kod -> [son_mesafe, en_uzun, en_kisa, start]
rows=[]
def kova(d):
    return ('≤ −600 m' if d<=-600 else '−599…−300 m' if d<=-300 else '−299…−100 m' if d<=-100 else 'aynı (±99 m)' if d<100 else '+100…+299 m' if d<300 else '+300…+599 m' if d<600 else '≥ +600 m')
KOV=['≤ −600 m','−599…−300 m','−299…−100 m','aynı (±99 m)','+100…+299 m','+300…+599 m','≥ +600 m']
for key in sorted(R):
    rs=R[key]; g=[f(r['ganyan']) for r in rs]; m=f(rs[0]['mesafe']) or 0
    ok=key[0]>='2022-01-01' and m and len(rs)>=5 and not any(x is None or x<=1 for x in g) and sum(r['sonuc'].strip()=='1' for r in rs)==1
    if ok:
        sv=sum(1/x for x in g)
        for r,x in zip(rs,g):
            s=ST.get(r['kod']); p=(1/x)/sv; w=r['sonuc'].strip()=='1'; F=[]
            if s:
                F.append('Değişim: '+kova(m-s[0]))
                if s[3]>=3 and m>=s[1]+200: F.append('Şimdiye kadarki en uzun mesafeden >=200 m daha uzun')
                if s[3]>=3 and m<=s[2]-200: F.append('Şimdiye kadarki en kısa mesafeden >=200 m daha kısa')
            else: F.append('İlk koşu (geçmiş yok)')
            rows.append((key[0],p,w,F))
    for r in rs:
        mm=f(r['mesafe']) or 0
        if not mm: continue
        s=ST.setdefault(r['kod'],[mm,mm,mm,0]); s[0]=mm; s[1]=max(s[1],mm); s[2]=min(s[2],mm); s[3]+=1
tarih=sorted({t for t,*_ in rows}); mid=tarih[len(tarih)//2]
names=[]
for *_,F in rows:
    for k in F:
        if k not in names: names.append(k)
sira=lambda n:(KOV.index(n[9:]) if n.startswith('Değişim: ') else 99,n)
names.sort(key=sira)
def tab(baslik,filt):
    L=[f'### {baslik}','','| Özellik | At | Kazanan | A/E | z | ilk yarı A/E | ikinci yarı A/E |','|---|---|---|---|---|---|---|']
    for ad in names:
        n=w=w1=w2=0;e=e1=e2=0.0
        for t,p,wi,F in rows:
            if ad not in F or not filt(p): continue
            n+=1;e+=p;w+=wi
            if t<mid: e1+=p;w1+=wi
            else: e2+=p;w2+=wi
        if n>=300 and e>0: L.append(f'| {ad} | {n:,} | {w:,} | {w/e:.2f} | {(w-e)/math.sqrt(e):+.1f} | {(w1/e1) if e1 else 0:.2f} | {(w2/e2) if e2 else 0:.2f} |')
    return L+['']
OUT=['# Mesafe değişimi testi','',f'at_gecmisi 2022–2026, {len(rows):,} at-koşu. Değişim = bugünkü mesafe − atın bir önceki koşusunun mesafesi. A/E>1: piyasa eksik fiyatlamış. |z|<3 zayıf, iki yarı aynı yönde değilse güvenme.','']
OUT+=tab('Tüm atlar',lambda p:True)+tab('Uzun atlar (piyasa p<%10)',lambda p:p<0.10)+tab('Orta (p %10-25)',lambda p:0.10<=p<0.25)+tab('Favori (p>=%25)',lambda p:p>=0.25)
open(os.path.join(K,'veri','mesafe_degisim_testi.md'),'w',encoding='utf-8').write('\n'.join(OUT)+'\n')
print('\n'.join(OUT))
