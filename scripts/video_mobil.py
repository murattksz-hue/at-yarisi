"""Compact, versioned monthly inputs for the Android predictor."""
from pathlib import Path
import csv,json,hashlib
from itertools import groupby
def encode(x):
    return json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()
def scalar(x):
    if not x:return None
    try:return float(x)
    except ValueError:return x
"""Son bölüm gözlemleri. Resmi sonuçlar yalnız geçmiş koşular içindir."""
from collections import Counter
import re

def incele(data,viraj=None,capalar=()):
    horses=data['atlar']
    ranks={str(a['NO']):{int(t):int(v) for t,v in (a.get('saniye_sira') or {}).items() if str(v).isdigit() and int(v)>0} for a in horses}
    times=sorted({t for r in ranks.values() for t in r})
    if len(times)<15:return {'durum':'yetersiz'}
    end=times[-1]
    start=viraj if viraj is not None else end-30
    boxes={int(t):b for t,b in (data.get('goruntu_at_kutulari') or {}).items()}
    def isolated(b,bs):
        return all(c is b or min(c[2],b[2])-max(c[0],b[0])<=0 for c in bs)
    def spread(t):
        bs=boxes.get(t,[])
        return sum(b[4]>=.45 and isolated(b,bs) for b in bs)
    candidates=[t for t in times if start<=t<=end-3 and spread(t)>=3]
    pick=max(candidates,key=lambda t:(spread(t),-t),default=None)
    points=[]
    for t,n,x,y in capalar:
        bs=boxes.get(t,[])
        hit=[b for b in bs if b[0]<=x<=b[2] and b[1]<=y<=b[3]]
        if len(hit)==1 and isolated(hit[0],bs) and t in ranks.get(str(n),{}):
            points.append(dict(sn=t,no=n,kutu=hit[0],kaynak='elle işaretlenen forma ve yayın bandı'))
    def stable(r,t):
        vals=[r[s] for s in range(t-2,t+3) if s in r]
        if vals:
            p,k=Counter(vals).most_common(1)[0]
            if k>=3:return p
    out=[]
    for a in horses:
        n=str(a['NO'])
        r=ranks[n]
        first,last=stable(r,start),stable(r,end-2)
        result=int(a['SONUC']) if str(a.get('SONUC')).isdigit() else None
        if not(first and last and result):continue
        lead=next((t for t in range(start,end-1) if all(r.get(s)==1 for s in range(t,t+3))),None)
        tags=[]
        if first==1:tags.append('önde')
        if first>1 and lead is not None:tags.append('liderliği aldı')
        if first>result:tags.append('sıra kazandı')
        if first<result:tags.append('sıra kaybetti')
        margin=a.get('FARK') if result==1 else None
        if result==last==1 and lead is not None:
            tags.append('lider bitirdi')
            if re.fullmatch(r'\s*\d+(?:[.,]\d+)? Boy\s*',margin or '') and float(margin.split()[0].replace(',','.'))>=2:
                tags.append('rahat finiş adayı (fark)')
        out.append(dict(no=n,at=a['AD'],kod=a.get('KOD'),baslangic=first,son_bant=last,sonuc=result,lider_sn=lead,fark=margin,etiket=tags))
    return dict(baslangic_sn=start,kaynak='görüntüden viraj çıkışı' if viraj is not None else 'son banttan 30 sn önce',ayrisma_adayi_sn=pick,kimlik=points,atlar=out)


import collections,statistics as st
def extract(k,rows):
 flow={}
 frames=collections.defaultdict(dict)
 for h,t in rows:
  for s,p in t.items():
   if 1<=p<=len(rows):frames[int(s)][h]=p
 frames={s:g for s,g in frames.items() if len(g)>=2 and len(set(g.values()))==len(g)}
 if len(frames)<15:return {}
 lo,hi=min(frames),max(frames)
 if hi-lo<25:return {}
 for h,t in rows:
  # Require temporal support. Missing numbers are never treated as last place.
  seq={s:g[h] for s,g in frames.items() if h in g and any(abs(frames.get(s+j,{}).get(h,100)-g[h])<=2 for j in [-1,1])}
  if len(seq)<15:continue
  parts=[[p for s,p in seq.items() if int((s-lo)*3/(hi+1-lo))==j] for j in range(3)]
  if min(map(len,parts))<3:continue
  scale=max(1,len(rows)-1)
  a,b,c=[1-(st.median(l)-1)/scale for l in parts]
  stable=sum(abs(p-seq[s-1]) for s,p in seq.items() if s-1 in seq)/len(seq)
  flow.setdefault(k,{})[h]=[round(x,4) for x in (a,b,c,c-b,stable,len(seq)/(1+hi-lo))]

 return flow.get(k,{})

# Hidden-state estimates from historical ranks and matching commentary.
# Fitted on races ending 2026-11-25; leave unmeasured entries absent.
_HMM = [[5.228368358332671e-05, 0.3788547194726589, 3.5266384811366534e-13, 0.621092996843405], [[0.5037856394594513, 0.36674187109769896, 0.1294599913085479, 1.2498134301779892e-05], [0.8181349907003571, 0.07977130039333002, 0.09960244913881626, 0.0024912597674966105], [0.00019857049781125147, 4.886571252669541e-07, 0.5428176715056641, 0.45698326933939926], [0.0620862547283247, 1.339765850725542e-06, 0.00019121885268881016, 0.9377211866531358]], [[0.000490136868281508, 6.4873289848989195e-06, 0.025041406311464173, 0.39207303193689025, 0.3705281175840528, 0.20831733704805144, 3.4371903579443413e-06, 2.755291766494927e-06, 4.401253542726815e-06, 0.0006274045772589096, 0.0023166348490344588, 0.0005888497603143926], [0.029494504664701108, 2.779111693562391e-06, 0.0007975499203950995, 0.9415669910280516, 0.00821284813255013, 0.014832691820973487, 0.00014121731911289994, 2.7058138225487494e-06, 3.0512700018990135e-06, 0.004794166511981883, 0.00012701675158003725, 2.447765513573004e-05], [0.017938098948112133, 1.0379519942573601e-05, 0.9614104863837534, 2.9984547647349584e-05, 0.00012682508451506038, 0.018766953744854778, 0.00028364249978400424, 1.7969701818496066e-05, 0.0013266078695327109, 9.271248153318948e-06, 2.5750900645959968e-05, 5.402955124015454e-05], [0.570772656159169, 0.22963688011369937, 0.1825619576242794, 8.834434681706933e-05, 0.01573974049610769, 6.598613818932802e-07, 0.0004462335770511774, 0.00034280297022163265, 0.00011605438387632199, 9.66176633731804e-07, 0.00029305521897800204, 6.490717845985261e-07]], [0.8156154267209272, 0.8679940919146908, 0.3365043139509147, 0.3902767620317273]]

def phase_scores(video, events):
    from math import isfinite
    try:
        from numpy import mean
    except ImportError:
        from statistics import fmean as mean
    from collections import defaultdict
    cues=defaultdict(list)
    for event in events:
        if event.get('olay') not in ('atak','liderligi_aldi','fark_acti'):
            continue
        try:
            lo,hi=float(event['anons_baslangic']),float(event['anons_bitis'])
            if isfinite(lo) and isfinite(hi) and 0<=lo<=hi:
                cues[str(event['no']),event['at_adayi']].append((lo,hi))
        except (KeyError,ValueError,TypeError):
            continue
    runners=video['atlar']
    n=len(runners)
    if n<2:return {}
    initial,transition,emission,power=_HMM
    out={}
    for a in runners:
        code=str(a.get('KOD'))
        if not code.isdigit():continue
        intervals=cues[str(a.get('NO')),a.get('AD')]
        samples=sorted((int(t),int(r)) for t,r in (a.get('saniye_sira') or {}).items()
                       if str(t).isdigit() and str(r).isdigit() and 0<int(r)<=n)
        if len(samples)<2:continue
        parts=min(len(samples),6)
        size,extra=divmod(len(samples),parts)
        post=None
        left=0
        for j in range(parts):
            block=samples[left:left+size+(j<extra)]
            left+=len(block)
            level=float(mean([(n-r)/(n-1) for t,r in block]))
            change=level-prev if j else 0.
            voice=any(lo<=block[-1][0] and hi>=block[0][0] for lo,hi in intervals)
            obs=3*(level>=.67)+(change>.04)+2*(change<-.04)+6*voice
            prior=initial if post is None else [sum(p*row[i] for p,row in zip(post,transition)) for i in range(4)]
            post=[p*row[obs] for p,row in zip(prior,emission)]
            prev=level
        out[code]=sum(x*y for x,y in zip(post,power))/sum(post)
    return out

def extend(out,root):
    dest=root/'detay'
    idx=json.loads((dest/'index.json').read_bytes())
    for month in idx:
        path=dest/(month+'.json')
        data=json.loads(path.read_bytes())
        for key,record in data.items():
            src=out/(key+'.json')
            if not src.exists():continue
            video=json.loads(src.read_bytes())
            if video.get('kosu',key)!=key:continue
            rows=[(str(a['KOD']),a.get('saniye_sira') or {}) for a in video['atlar'] if str(a.get('KOD')).isdigit()]
            z=incele(video)
            final={str(a['kod']):[a['baslangic'],a['son_bant'],a['sonuc'],a['lider_sn'],a['fark']] for a in z.get('atlar',[]) if str(a['kod']).isdigit()}
            voice=out.parent/'video_ses'/(key+'.json')
            events=json.loads(voice.read_bytes()).get('olaylar',[]) if voice.exists() else []
            record[3:]=[extract(key,rows),final,phase_scores(video,events)]
        b=encode(data)
        path.write_bytes(b)
        idx[month]=hashlib.sha256(b).hexdigest()
    (dest/'index.json').write_bytes(encode(idx))

def build(out):
    root=out/'mobil';root.mkdir(exist_ok=True)
    index={}
    with (out/'profil.csv').open(encoding='utf-8-sig') as f:
        reader=csv.reader(f,delimiter=';')
        header=next(reader)
        assert len(header)==48 and header[:3]==['kosu','kod','at']
        for month,rows in groupby(reader,lambda r:r[0][:6]):
            records=[]
            for day,group in groupby(rows,lambda r:r[0][:8]):
                races=json.loads((out/'analiz22'/f'{day}.json').read_bytes())['kosular']
                for r in group:
                    key,code,name=r[:3]
                    a=races[key]['atlar'].get(code,{})
                    moves=a.get('13',{}).get('ayrik_sira_kazanim_sn')
                    gain=a.get('17',{}).get('erken_bitis_sira_farki')
                    x=[scalar(r[i]) for i in (0,3,4,6,10,12,13,15,16,18,19,20,21,9,30,32,37,42,7,14)]
                    records.append([code,name,x+[None,len(moves) if moves is not None else None,gain]])
            if month in index:raise ValueError(month)
            b=encode(records)
            index[month]=[hashlib.sha256(b).hexdigest(),len(records)]
            (root/f'{month}.json').write_bytes(b)
    from video_esle import publish
    publish(out,root,encode)
    extend(out,root)
    if index:(root/'index.json').write_bytes(encode(index))
if __name__=='__main__':build(Path('veri/video_analiz'))

