"""Sentetik zemine geçiş testi: sentetik pistte koşan atlar, bir önceki koşularının zeminine göre (Kum→Sentetik, Çim→Sentetik, Sentetik→Sentetik) ve sentetikte ilk kez / daha önce koşmuş olmalarına göre piyasanın ötesinde bilgi veriyor mu? Kullanım: sentetik_gecis_testi.py -> veri/sentetik_gecis_testi.md
Özellikler yalnızca koşudan ÖNCEKİ geçmişten (kronolojik, sızıntı yok; at_gecmisi 2020+, değerlendirme 2022+; yalnızca bugünkü pisti Sentetik olan koşular). A/E = kazanma / kapanış ganyanından normalize beklenen; z=(w-e)/sqrt(e). Kazanma oranı = kazanan/at.
Gruplar: tüm atlar, uzun atlar (piyasa p<%10), orta (%10-25), favori (>=%25). Yalnızca okur; yazar veri/sentetik_gecis_testi.md."""
import os,glob,gzip,csv,io,math,collections
K=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def f(v):
    try: return float(str(v).replace(',','.'))
    except Exception: return None
R=collections.defaultdict(list)
for fn in sorted(glob.glob(os.path.join(K,'veri','at_gecmisi','*','*.csv.gz'))):
    for r in csv.DictReader(io.TextIOWrapper(gzip.open(fn),encoding='utf-8')): R[(r['tarih'],r['hip'],r['kosu'])].append(r)
H={}   # kod -> [son_pist, sentetik_start, toplam_start]
rows=[]
for key in sorted(R):
    rs=R[key]; g=[f(r['ganyan']) for r in rs]; pist=(rs[0]['pist'] or '').strip()
    if pist=='Sentetik' and key[0]>='2022-01-01' and len(rs)>=5 and not any(x is None or x<=1 for x in g) and sum(r['sonuc'].strip()=='1' for r in rs)==1:
        sv=sum(1/x for x in g)
        for r,x in zip(rs,g):
            s=H.get(r['kod']); p=(1/x)/sv; w=r['sonuc'].strip()=='1'; F=[]
            if not s or s[2]<1: F.append('İlk koşu (geçmiş yok)')
            else:
                F.append(f'Geçiş: {s[0]}→Sentetik'+(' (sentetikte İLK KEZ)' if s[1]==0 else ' (sentetikte daha önce koşmuş)') if s[0]!='Sentetik' else 'Geçiş: Sentetik→Sentetik')
                if s[0]!='Sentetik': F.append(f'Geçiş (hepsi): {s[0]}→Sentetik')
                if s[0]!='Sentetik' and s[2]>=3 and s[1]==0: F.append(f'{s[0]}→Sentetik ilk kez, >=3 start')
            rows.append((key[0],p,w,F))
    for r in rs:
        pp=(r['pist'] or '').strip(); s=H.setdefault(r['kod'],['',0,0]); s[0]=pp; s[1]+=(pp=='Sentetik'); s[2]+=1
tarih=sorted({t for t,*_ in rows}); mid=tarih[len(tarih)//2]
names=[]
for *_,F in rows:
    for k in F:
        if k not in names: names.append(k)
names.sort()
def tab(baslik,filt):
    L=[f'### {baslik}','','| Özellik | At | Kazanan | Kazanma oranı | A/E | z | ilk yarı A/E | ikinci yarı A/E |','|---|---|---|---|---|---|---|---|']
    for ad in names:
        n=w=w1=w2=0;e=e1=e2=0.0
        for t,p,wi,F in rows:
            if ad not in F or not filt(p): continue
            n+=1;e+=p;w+=wi
            if t<mid: e1+=p;w1+=wi
            else: e2+=p;w2+=wi
        if n>=200 and e>0: L.append(f'| {ad} | {n:,} | {w:,} | %{100*w/n:.1f} | {w/e:.2f} | {(w-e)/math.sqrt(e):+.1f} | {(w1/e1) if e1 else 0:.2f} | {(w2/e2) if e2 else 0:.2f} |')
    return L+['']
OUT=['# Sentetik zemine geçiş testi','',f'at_gecmisi, bugünkü pist Sentetik olan {len(rows):,} at-koşu (2022–2026). A/E>1: piyasa eksik fiyatlamış. |z|<3 zayıf, iki yarı aynı yönde değilse güvenme. Bölme tarihi {mid}.','']
OUT+=tab('Tüm atlar',lambda p:True)+tab('Uzun atlar (piyasa p<%10)',lambda p:p<0.10)+tab('Orta (p %10-25)',lambda p:0.10<=p<0.25)+tab('Favori (p>=%25)',lambda p:p>=0.25)
open(os.path.join(K,'veri','sentetik_gecis_testi.md'),'w',encoding='utf-8').write('\n'.join(OUT)+'\n')
print('\n'.join(OUT))
