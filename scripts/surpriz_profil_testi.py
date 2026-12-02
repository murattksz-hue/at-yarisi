"""Sürpriz profili tüm koşan atlarda testi (2.12): 45 canlı sürprizin normal kazananlardan ayrıldığı özellikler (önceki koşuda 7+, 13+ atlı koşu, HP sırası ilk 3 değil, jokey değişti) piyasa ötesinde bilgi veriyor mu?
Uzun atlar (p<%10) içinde özellik sayısına göre A/E (kazanan / piyasanın beklediği), z, iki yarı. Veri at_gecmisi 2022+ (>=5 at, ganyan tam, tek kazanan), özellikler yalnızca koşudan önceki geçmişten, HP sırası = 1 + kesin büyük sayısı (eşitlik kuralı). Yazar veri/surpriz_profil_testi.md."""
import os,glob,gzip,csv,io,math,collections
K=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def f(v):
    try: return float(str(v).replace(',','.'))
    except Exception: return None
R=collections.defaultdict(list)
for fn in sorted(glob.glob(os.path.join(K,'veri','at_gecmisi','*','*.csv.gz'))):
    for r in csv.DictReader(io.TextIOWrapper(gzip.open(fn),encoding='utf-8')): R[(r['tarih'],r['hip'],r['kosu'])].append(r)
LS={}; LJ={}   # kod -> önceki sonuç sırası, önceki jokey
ROWS=[]   # (tarih, özellik sayısı, bayraklar, kazandı, beklenen)
for key in sorted(R):
    rs=R[key]; g=[f(r['ganyan']) for r in rs]
    gec=len(rs)>=5 and not any(x is None or x<=1 for x in g) and sum(r['sonuc'].strip()=='1' for r in rs)==1
    if gec and key[0]>='2022-01-01':
        sv=sum(1/x for x in g); hp=[f(r['hp']) for r in rs]; hv=[v for v in hp if v]
        for i,r in enumerate(rs):
            p=(1/g[i])/sv
            if p>=.10: continue
            ps=LS.get(r['kod']); 
            if ps is None: continue   # ilk koşu: ayrı sınıf, burada yok
            b=[ps>=7, len(rs)>=13, bool(hp[i] and len(hv)>2 and 1+sum(v>hp[i] for v in hv)>3), (r['jokey'] or '').strip()!=LJ.get(r['kod'],'')]
            ROWS.append((key[0],sum(b),b,r['sonuc'].strip()=='1',p))
    for r in rs:
        s=r['sonuc'].strip(); LS[r['kod']]=int(s) if s.isdigit() else 9; LJ[r['kod']]=(r['jokey'] or '').strip()
tar=sorted({x[0] for x in ROWS}); mid=tar[len(tar)//2]
def ae(S):
    w=sum(x[3] for x in S); e=sum(x[4] for x in S); z=(w-e)/math.sqrt(sum(x[4]*(1-x[4]) for x in S)) if S else 0
    return len(S),w,e,(w/e if e else 0),z
O=['# Sürpriz profili testi (uzun atlar, p<%10)','',f'{len(ROWS):,} at-koşu (ilk koşu hariç), bölme tarihi {mid}. Özellikler: önceki koşuda 7+, 13+ atlı koşu, HP sırası ilk 3 dışı, jokey değişti.','','| Özellik sayısı | At-koşu | Kazanan | Beklenen | A/E | z | İlk yarı A/E | İkinci yarı A/E |','|---|---|---|---|---|---|---|---|']
for k in range(5):
    S=[x for x in ROWS if x[1]==k]; n,w,e,a,z=ae(S); a1=ae([x for x in S if x[0]<mid])[3]; a2=ae([x for x in S if x[0]>=mid])[3]
    O.append(f'| {k} | {n:,} | {w} | {e:.0f} | {a:.2f} | {z:+.1f} | {a1:.2f} | {a2:.2f} |')
O+=['','| Tek özellik (olan) | At-koşu | A/E | z | İlk yarı | İkinci yarı |','|---|---|---|---|---|---|']
for j,ad in enumerate(('önceki koşuda 7+','13+ atlı koşu','HP sırası ilk 3 dışı','jokey değişti')):
    S=[x for x in ROWS if x[2][j]]; n,w,e,a,z=ae(S); O.append(f'| {ad} | {n:,} | {a:.2f} | {z:+.1f} | {ae([x for x in S if x[0]<mid])[3]:.2f} | {ae([x for x in S if x[0]>=mid])[3]:.2f} |')
open(os.path.join(K,'veri','surpriz_profil_testi.md'),'w',encoding='utf-8').write('\n'.join(O)+'\n'); print('\n'.join(O))
