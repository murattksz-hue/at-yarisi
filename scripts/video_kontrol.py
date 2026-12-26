"""Salt okunur ölçüm denetimi. Video silmez, onay yazmaz."""
import math
from statistics import median
from datetime import datetime

def num(x):
    try:
        v=float(str(x).replace(',','.'))
        return v if math.isfinite(v) else None
    except (ValueError,TypeError):return None

def valid(x,lo,hi):
    return num(x) is not None and lo<=num(x)<=hi

def before(b,date):
    try:
        t=datetime.fromisoformat(b['olusturma_tr'])
        start=datetime.fromisoformat(str(date)+'T'+b['saat']+'+03:00')
        return t.date()==date and t<start
    except (KeyError,TypeError,ValueError):return False

def visual(h):
    traces=h.get('izler',{})
    seen={(str(j),v[0]):v[1:5] for j,seq in traces.items() for v in seq
          if len(v)>=6 and 0<=v[1]<v[3]<=864 and 0<=v[2]<v[4]<=374 and valid(v[5],0,1)}
    lines={r[0]:r[1:] for r in h.get('cizgi_adaylari',[]) if len(r)==5}
    def position(t,j,v):
        box=seen.get((str(j),t))
        if not box or t not in lines or not valid(v,-960,960):return False
        a,b,c,d=lines[t];x=(box[0]+box[2])/2
        if a==c or not min(a,c)<=x<=max(a,c):return False
        slope=(d-b)/(c-a)
        return abs((box[3]-b-slope*(x-a))/math.hypot(1,slope)-float(v))<.06
    def pair(a,b,j,k,o):
        if not 0<=a<b<300 or j==k or not valid(o,.12,1) or (b-a)*4%1:return False
        peak=0
        for i in range(round((b-a)*4)+1):
            t=a+i/4
            u=seen.get((str(j),t));v=seen.get((str(k),t))
            if not u or not v:return False
            inter=math.prod(max(0,min(u[l+2],v[l+2])-max(u[l],v[l])) for l in (0,1))
            ratio=inter/(sum((w[2]-w[0])*(w[3]-w[1]) for w in (u,v))-inter)
            if ratio<=.12:return False
            peak=max(peak,ratio)
        return abs(peak-float(o))<=.00051
    pos=sum(position(*row) for row in h.get('cizgiye_gore_piksel',[]))
    overlaps=sum(pair(*row) for row in h.get('surekli_ortusme',[]))
    rhythms=0
    for row in h.get('ritim_aday_hz',[]):
        if len(row)!=4:continue
        j,t,f,z=row
        if not valid(f,1.4,3.5) or len(z)!=36 or not all(valid(v,0,1) for v in z):continue
        if not all((str(j),t+i/4) in seen for i in range(12)):continue
        # Independent period check via normalized autocorrelation.
        mean=sum(z)/36
        lag=round(12/f)
        x=[u-mean for u in z[:-lag]];y=[u-mean for u in z[lag:]]
        den=math.sqrt(sum(u*u for u in x)*sum(u*u for u in y))
        if den and sum(u*v for u,v in zip(x,y))/den>.45:rhythms+=1
    return {4:pos,6:overlaps,19:rhythms}

def audit(r,horses):
    runners=r['atlar'];n=len(runners)
    ids=[str(a.get('KOD')) for a in runners]
    if not n or len(set(ids))!=n or any(x in ('None','') for x in ids):
        return dict(at=n,gecen=[0]*22,aday={},hata='At kimliği eksik veya tekrarlı')
    def group(k,i):
        d=horses.get(k,{})
        return d.get(i,d.get(str(i),{}))
    probs=[num(group(k,22).get('p')) for k in ids]
    odds=[num(a.get('AGF1')) for a in runners]
    win=sum(str(a.get('SONUC'))=='1' for a in runners)==1
    okp=win and all(valid(p,0,1) for p in probs) and abs(sum(probs)-1)<.01
    oka=win and all(valid(p,0,100) for p in odds) and 98<=sum(odds)<=102
    counts=[0]*22
    for a,k,p,odd in zip(runners,ids,probs,odds):
        def get(i,f):return group(k,i).get(f)
        def check(i,f,lo,hi):return valid(get(i,f),lo,hi)
        def same(i,f,x):return num(x) is not None and num(get(i,f))==num(x)
        t={int(s):int(v) for s,v in a.get('saniye_sira',{}).items() if str(s).isdigit() and str(v).isdigit() and 1<=int(v)<=n}
        usable=len(t)>=15 and len(t)==len(a.get('saniye_sira',{})) and a.get('stil')!='Yetersiz'
        pos=num(a.get('SONUC'));won=int(pos==1)
        early=num(a.get('erken'));gain=num(a.get('sira_kazanci'))
        moves=get(13,'ayrik_sira_kazanim_sn')
        attacks=usable and isinstance(moves,list) and all(
            (i==0 or s-moves[i-1]>=6) and all(j in t for j in range(s-5,s+1)) and
            median(t[j] for j in range(s-5,s-2))-median(t[j] for j in range(s-2,s+1))>=2 for i,s in enumerate(moves))
        smooth={s:median(t[j] for j in (s-1,s,s+1) if j in t) for s in t}
        repass=any(smooth.get(s-1)==1 and smooth[s]>1 and any(smooth.get(j)==1 and all(q in t for q in range(s,j+1)) for j in range(s+1,s+11)) for s in t)
        tests=[
          same(1,'start',a.get('START')) and check(1,'start',1,99) and same(1,'erken',early),
          usable and get(2,'stil')==a.get('stil') and a.get('stil') not in (None,'Belirsiz') and same(2,'son',a.get('son')),
          usable and same(3,'okunan_sn',len(t)) and same(3,'lider_sn',sum(v==1 for v in t.values())),
          False,usable and same(5,'son_kazanc',gain),False,
          bool(a.get('JOKEYADI')) and get(7,'jokey')==a['JOKEYADI'] and check(7,'jokey_degisti',0,1),
          bool(r.get('pist')) and get(8,'pist')==r['pist'] and same(8,'mesafe',r.get('mesafe')) and check(8,'ayni_pist',0,1),
          same(9,'kilo',a.get('KILO')) and check(9,'dinlenme',0,5000) and check(9,'galop_gun',1,365) and check(9,'galop_400',15,60),
          oka and odd<10 and pos is not None and get(10,'dusuk_agf_ilk3')==(pos<=3),
          check(11,'tempo_verili_at',1,n) and check(11,'tempo_lider_adet',0,num(get(11,'tempo_verili_at'))) and check(11,'erken_lider_adayi',0,1),
          check(12,'rakip_ortalama',0,1),attacks,usable and same(14,'yeniden_lider',int(repass)),
          check(15,'onceki_kosu_ic_start_kazanc',0,1) and check(15,'onceki_kosu_diger_start_kazanc',0,1),
          check(16,'onceki_uc_sira_iyilesme',-99,99),
          usable and early is not None and pos is not None and same(17,'erken_bitis_sira_farki',early-pos),
          bool(a.get('EKURI')) and str(a['EKURI'])!='0' and same(18,'ekuri_es',int(any(b is not a and b.get('EKURI')==a['EKURI'] for b in runners))),
          False,bool(a.get('ANTRENORADI')) and get(20,'antrenor')==a['ANTRENORADI'] and check(20,'antrenor_son100',0,1),
          oka and same(21,'sonuc',pos) and same(21,'agf',odd) and same(21,'agf_fark',round(won-odd/100,4)),
          okp and pos is not None and same(22,'hata_kare',round((won-p)**2,6)) and same(22,'sira',1+sum(q>p for q in probs))]
        for i,v in enumerate(tests):counts[i]+=int(bool(v))
    return dict(at=n,gecen=counts,aday=visual(r.get('hareket',{})))
