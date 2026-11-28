"""Hangi koşu grupları gözden kaçan kazanana açık? (28.11, kullanıcı isteği) Kullanım: kosu_grubu_surpriz.py -> veri/kosu_riski/kosu_grubu_surpriz.md
Koşunun at sayısı dışındaki özellikleri: çeşit (aile), ırk, yaş grubu, cinsiyet (yalnız dişi / karışık), mesafe bandı, zemin, hipodrom, at sayısı bandı, ve birkaç kombinasyon.
Ölçüler (>=5 at, ganyan tam, tek kazanan, 2022+): favori kazandı, gözden kaçan kazanan (ganyan>=10), kazananın piyasa ilk 3 dışından gelmesi. z = (oran - genel oran)/sqrt(p(1-p)/n). Yarılar: iki yarıda da genel orandan yüksek/düşük ise tutarlı.
Yalnızca okur; yazar veri/kosu_riski/kosu_grubu_surpriz.md ve kosu_grubu_surpriz.json."""
import os,glob,gzip,csv,io,math,json,collections,sys
K=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,os.path.join(K,'scripts')); import kosu_tipi as KT
def f(v):
    try: return float(str(v).replace(',','.'))
    except Exception: return None
def sex(y):
    t=(y or '').split(); return t[-1] if t else ''
rows=[]
for fn in sorted(glob.glob(os.path.join(K,'veri','at_gecmisi','202[2-6]','*.csv.gz'))):
    R=collections.defaultdict(list)
    for r in csv.DictReader(io.TextIOWrapper(gzip.open(fn),encoding='utf-8')): R[(r['tarih'],r['hip'],r['kosu'])].append(r)
    for key,rs in R.items():
        g=[f(r['ganyan']) for r in rs]
        if len(rs)<5 or any(x is None or x<=1 for x in g) or sum(r['sonuc'].strip()=='1' for r in rs)!=1: continue
        wi=[i for i,r in enumerate(rs) if r['sonuc'].strip()=='1'][0]
        sira=1+sum(1 for x in g if x<g[wi]); fav=min(range(len(rs)),key=lambda i:g[i])==wi
        t=KT.tur(rs[0]['tur'] or ''); aile=KT.aile(t); gr=(rs[0]['grup'] or '').strip(); irk='Arap' if gr.endswith('A') else 'İngiliz'
        yas=gr.rstrip('Aİ') or '?'; sx=[sex(r['yas']) for r in rs]
        cins='yalnız dişi' if all(s in ('d','k') for s in sx) else 'karışık'
        n=len(rs); nb='5-8 at' if n<=8 else '9-11 at' if n<=11 else '12-14 at' if n<=14 else '15+ at'
        F={'çeşit':aile,'ırk':irk,'yaş grubu':yas,'cinsiyet':cins,'mesafe':KT.mesafe_band(rs[0]['mesafe']),'zemin':(rs[0]['pist'] or '').strip(),'hipodrom':key[1],'at sayısı':nb,
           'çeşit+ırk':f'{irk} {aile}','çeşit+ırk+yaş':f'{irk} {aile} {yas}','çeşit+yaş':f'{aile} {yas}','çeşit+ırk+at sayısı':f'{irk} {aile} {nb}','çeşit+cinsiyet':f'{aile} {cins}'}
        rows.append((key[0],F,int(fav),int(g[wi]>=10),int(sira>3)))
tar=sorted({r[0] for r in rows}); mid=tar[len(tar)//2]; N=len(rows)
G=[sum(r[i] for r in rows)/N for i in (2,3,4)]
S=collections.defaultdict(lambda:[0,0,0,0,0,0,0,0])  # n,fav,gan10,miss3, ilk yarı n,miss3 ; ikinci yarı n,miss3
for t,F,fv,g10,m3 in rows:
    for k,v in F.items():
        x=S[(k,v)]; x[0]+=1;x[1]+=fv;x[2]+=g10;x[3]+=m3
        if t<mid: x[4]+=1;x[5]+=m3
        else: x[6]+=1;x[7]+=m3
z=lambda p,p0,n:(p-p0)/math.sqrt(p0*(1-p0)/n)
OUT=['# Koşu grupları: gözden kaçan kazanana açık olanlar','',f'at_gecmisi 2022–2026, {N:,} koşu. Genel: favori kazandı %{100*G[0]:.0f}, ganyan>=10 kazanan %{100*G[1]:.0f}, kazanan piyasa ilk 3 dışı %{100*G[2]:.0f}. z: genel orana göre. Yarılar (ilk/ikinci) aynı yönde ise tutarlı.','']
J={}
for kat in ['çeşit','ırk','yaş grubu','cinsiyet','mesafe','zemin','hipodrom','at sayısı','çeşit+ırk','çeşit+yaş','çeşit+cinsiyet','çeşit+ırk+yaş','çeşit+ırk+at sayısı']:
    L=[(v,x) for (k,v),x in S.items() if k==kat and x[0]>=(300 if '+' not in kat else 400)]
    L.sort(key=lambda a:-a[1][3]/a[1][0])
    OUT+=[f'## {kat}','','| Grup | Koşu | Favori kazandı | Ganyan>=10 kazanan | İlk 3 dışı kazanan | z (ilk 3 dışı) | yarılar (ilk 3 dışı) |','|---|---|---|---|---|---|---|']
    for v,x in L:
        p=x[3]/x[0]; h1=x[5]/x[4] if x[4] else 0; h2=x[7]/x[6] if x[6] else 0
        OUT.append(f'| {v} | {x[0]:,} | %{100*x[1]/x[0]:.0f} | %{100*x[2]/x[0]:.0f} | %{100*p:.0f} | {z(p,G[2],x[0]):+.1f} | %{100*h1:.0f} / %{100*h2:.0f} |')
        J[f'{kat}:{v}']=[x[0],round(x[1]/x[0],3),round(x[2]/x[0],3),round(p,3)]
    OUT.append('')
od=os.path.join(K,'veri','kosu_riski'); os.makedirs(od,exist_ok=True)
open(os.path.join(od,'kosu_grubu_surpriz.md'),'w',encoding='utf-8').write('\n'.join(OUT)+'\n')
json.dump({'genel':G,'segmentler':J},open(os.path.join(od,'kosu_grubu_surpriz.json'),'w',encoding='utf-8'),ensure_ascii=False)
print('\n'.join(OUT))
