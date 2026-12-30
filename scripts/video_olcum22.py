"""Yarış sonrası gözlemler. Kimlik, sağlık veya tahmin onayı üretmez."""
import datetime as dt
import json, math, statistics
from pathlib import Path
from functools import lru_cache

def norm(txt):
    return ' '.join(str(txt).upper().translate(str.maketrans('İŞÜÖÇĞ','ISUOCG')).split())

@lru_cache(4)
def predictions(root,date):
    path=Path(root)/'tahminler_10dk'/(date+'.json')
    if not path.is_file():return {}
    data=json.loads(path.read_text(encoding='utf-8-sig'))
    if data.get('tarih')!=date:return {}
    return {norm(k):v for k,v in data.get('kosular',{}).items()}

def score(b,date,runners):
    try:
        stamp=dt.datetime.fromisoformat(b['olusturma_tr'])
        race=dt.datetime.fromisoformat(date+'T'+b['saat']+'+03:00')
        if stamp.tzinfo is None or stamp.astimezone(race.tzinfo).date()!=race.date() or stamp>=race:return
        probs={norm(a['ad']):float(a['p_birlesik10']) for a in b['atlar']}
        if len(probs)!=len(b['atlar']) or len(probs)<2 or len(probs)!=len(runners):return
        if any(not 0<=p<=1 for p in probs.values()) or abs(sum(probs.values())-1)>.01:return
        if set(probs)!={norm(a['AD']) for a in runners} or '' in probs:return
        winners=[norm(a['AD']) for a in runners if str(a.get('SONUC'))=='1']
        if len(winners)!=1:return
        w=winners[0]
        order=[norm(s) for s in b['secim_ilk3']]
        if len(order)!=min(3,len(probs)) or len(set(order))!=len(order) or not set(order)<=set(probs) or norm(b['secim_1'])!=order[0]:return
        return dict(olusturma_tr=b['olusturma_tr'],kazanan=w,ilk1=order[0]==w,ilk3=w in order,
                    kazanan_p=probs[w],brier=round(sum((p-int(k==w))**2 for k,p in probs.items()),6),
                    kayip_log=round(-math.log(probs[w]),6) if probs[w]>0 else None)
    except (KeyError,TypeError,ValueError,AttributeError):return

def effort(runners):
    # Early and late positions use the same common time axis, with no interpolation.
    traces={str(a['NO']):{int(t):int(p) for t,p in (a.get('saniye_sira') or {}).items()
            if str(t).isdigit() and str(p).isdigit() and 1<=int(p)<=len(runners)} for a in runners}
    if len(traces)<3 or len(traces)!=len(runners):return {}
    ts=sorted(set().union(*(set(h) for h in traces.values())))
    common=[]
    for t in ts:
        places=[h[t] for h in traces.values() if t in h]
        if len(places)>=3 and len(set(places))==len(places):common.append(t)
    if not common or common[-1]-common[0]<30:return {}
    end=common[-1]
    result={}
    for n,h in traces.items():
        times=[t for t in common if end-23<=t<=end and t in h]
        if len(times)<20 or times[0]>end-22 or times[-1]<end-1 or any(b-a>2 for a,b in zip(times,times[1:])):continue
        windows=[[h[t] for t in times if start<=t<start+8] for start in (end-23,end-15,end-7)]
        if min(map(len,windows))<6:continue
        x,y,z=map(statistics.median,windows)
        result[n]=dict(medyan_sira=[x,y,z],son_pencere_kazanci=y-z,toplam_kazanc=x-z,
                       once_yukseldi_sonra_geriledi=y<=x-2 and z>=y+2,gozlem=len(times))
    if result:return dict(son_tablo_sn=end,pencere_sn=8,at_no=result,sinir='Göreli sıra değişimi. Fiziksel enerji ve yorgunluk ölçülmedi.')
    return {}

def cadence(motion):
    # 36 samples at 12 Hz. Reject isolated spectral peaks and mixed tracks.
    legs={(str(j),float(t),float(f)) for j,t,f in (motion.get('adaylar') or {}).get('ritim_aday',[])}
    accepted=[]
    for j,t,f,z in motion.get('ritim_aday_hz',[]):
        if len(z)!=36 or not 1.4<=f<=3.5 or not all(0<=v<=1 for v in z):continue
        if (str(j),float(t),float(f)) not in legs:continue
        track=motion.get('izler',{}).get(str(j),motion.get('izler',{}).get(j,[]))
        seen={round(r[0]*12) for r in track if len(r)>=6 and r[5]>=.45 and r[4]-r[2]>=36}
        if not all(i in seen for i in range(math.ceil(t*4)*3,round(t*12)+36,3)):continue
        if any(str(j) in (str(a),str(b)) and t<=u<t+3 for u,a,b,*_ in motion.get('ortusme',[])):continue
        lag=round(12/f)
        try:rho=statistics.correlation(z[:-lag],z[lag:])
        except statistics.StatisticsError:continue
        if rho<.55:continue
        accepted.append(dict(anonim_iz=j,baslangic=t,ritim_hz=f,korelasyon=round(rho,3)))
    if accepted:return dict(adaylar=accepted,sinir='Bacak bölgesinde ritim adayı. At numarası, adım sayısı ve boyu doğrulanmadı.')

def measure(key,video,root=Path('veri')):
    day,city,num=key.split('_')
    date=dt.datetime.strptime(day,'%Y%m%d').date().isoformat()
    runners=video.get('atlar') or []
    b=predictions(root,date).get(city+'|'+num,{})
    return {i:v for i,v in [('13',effort(runners)),('19',cadence(video.get('hareket') or {})),
                             ('22',score(b,date,runners))] if v}
