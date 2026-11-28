"""Jokey x hipodrom testi: hangi jokey hangi hipodromda daha iyi, ve bu piyasanın ötesinde bilgi veriyor mu? Kullanım: jokey_hipodrom_testi.py -> veri/jokey_hipodrom_testi.md
Bölüm 1 (betimleyici, 2022+): hipodrom bazında >=150 binişli jokeyler, kazanma oranı ve A/E (kazanma / kapanış ganyanından normalize beklenen), z=(w-e)/sqrt(e). Sıralama seçim yanlılığı taşır (aynı veride en iyiyi seçmek), tahmin değildir.
Bölüm 2 (öngörü, sızıntı yok): her biniş için jokeyin o hipodromda o güne kadarki A/E'si (>=50 biniş) ve tüm hipodromlardaki A/E'sine göre farkı; gruplar sonraki binişlerde piyasayı yeniyor mu. İki yarıya bölünür.
Kaynak: veri/at_gecmisi 2022–2026 (>=5 at, ganyan tam, tek kazanan). Yalnızca okur; yazar veri/jokey_hipodrom_testi.md."""
import os,glob,gzip,csv,io,math,collections
K=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def f(v):
    try: return float(str(v).replace(',','.'))
    except Exception: return None
R=collections.defaultdict(list)
for fn in sorted(glob.glob(os.path.join(K,'veri','at_gecmisi','202[2-6]','*.csv.gz'))):
    for r in csv.DictReader(io.TextIOWrapper(gzip.open(fn),encoding='utf-8')): R[(r['tarih'],r['hip'],r['kosu'])].append(r)
JH=collections.defaultdict(lambda:[0,0,0.0]); JA=collections.defaultdict(lambda:[0,0,0.0])   # n,w,e
rows=[]
for key in sorted(R):
    rs=R[key]; g=[f(r['ganyan']) for r in rs]
    if len(rs)<5 or any(x is None or x<=1 for x in g) or sum(r['sonuc'].strip()=='1' for r in rs)!=1: continue
    sv=sum(1/x for x in g)
    for r,x in zip(rs,g):
        j=(r['jokey'] or '').strip()
        if not j: continue
        p=(1/x)/sv; w=r['sonuc'].strip()=='1'
        h=JH[(j,key[1])]; a=JA[j]
        F=[]
        if h[0]>=50 and a[0]>=200 and h[2]>0 and a[2]>0:
            hr=h[1]/h[2]; ar=a[1]/a[2]
            if ar>=1.10: F.append('Jokey TÜM hipodromlarda A/E >=1,10 (>=200 biniş)')
            if ar<=0.90: F.append('Jokey TÜM hipodromlarda A/E <=0,90 (>=200 biniş)')
            if hr>=1.15: F.append('Jokey bu hipodromda A/E >=1,15 (>=50 biniş)')
            if hr<=0.85: F.append('Jokey bu hipodromda A/E <=0,85 (>=50 biniş)')
            if hr-ar>=0.20: F.append('Hipodrom A/E, jokeyin genel A/E\'sinden >=0,20 yüksek')
            if hr-ar<=-0.20: F.append('Hipodrom A/E, jokeyin genel A/E\'sinden >=0,20 düşük')
        rows.append((key[0],p,w,F))
        h[0]+=1;h[1]+=w;h[2]+=p;a[0]+=1;a[1]+=w;a[2]+=p
tar=sorted({t for t,*_ in rows}); mid=tar[len(tar)//2]
OUT=['# Jokey x hipodrom testi','',f'at_gecmisi 2022–2026, {len(rows):,} biniş. A/E>1: piyasa eksik fiyatlamış. |z|<3 zayıf.','','## 1) Hipodrom bazında jokeyler (>=150 biniş, A/E\'ye göre)','','Seçim yanlılığı: sıralama aynı veride yapıldı, tahmin sayılmaz.','']
byh=collections.defaultdict(list)
for (j,h),(n,w,e) in JH.items():
    if n>=150 and e>0: byh[h].append((w/e,j,n,w,e))
for h in sorted(byh):
    L=sorted(byh[h],reverse=True)
    OUT+=[f'### {h}','','| Jokey | Biniş | Kazanan | Kazanma oranı | A/E | z |','|---|---|---|---|---|---|']
    sel=L[:5]+[x for x in L[-3:] if x not in L[:5]]
    for a,j,n,w,e in sel: OUT.append(f'| {j} | {n} | {w} | %{100*w/n:.1f} | {a:.2f} | {(w-e)/math.sqrt(e):+.1f} |')
    OUT.append('')
OUT+=['## 2) Öngörü testi (sızıntısız)','','| Grup | Biniş | Kazanan | A/E | z | ilk yarı A/E | ikinci yarı A/E |','|---|---|---|---|---|---|---|']
names=[]
for *_,F in rows:
    for k in F:
        if k not in names: names.append(k)
for ad in names:
    n=w=w1=w2=0;e=e1=e2=0.0
    for t,p,wi,F in rows:
        if ad not in F: continue
        n+=1;e+=p;w+=wi
        if t<mid: e1+=p;w1+=wi
        else: e2+=p;w2+=wi
    if n>=300 and e>0: OUT.append(f'| {ad} | {n:,} | {w:,} | {w/e:.2f} | {(w-e)/math.sqrt(e):+.1f} | {(w1/e1) if e1 else 0:.2f} | {(w2/e2) if e2 else 0:.2f} |')
open(os.path.join(K,'veri','jokey_hipodrom_testi.md'),'w',encoding='utf-8').write('\n'.join(OUT)+'\n')
print('\n'.join(OUT))
