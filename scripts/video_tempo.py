"""Yalnız geçmiş günlerden karşılaştırma. Son 800 koşuya aittir."""
import json,re,statistics as st
from pathlib import Path
from collections import defaultdict

def seconds(s):
    m=re.fullmatch(r'(\d{1,2})[.:]([0-5]\d)[.,](\d\d)',str(s).strip())
    if m:
        a,b,c=map(int,m.groups())
        return round(60*a+b+c/100,2)

def context(r,h):
    surface=r.get('PISTADI_TR')
    field={'Çim':'CIM_TR','Kum':'KUM_TR'}.get(surface)
    parts=[seconds(s) for s in re.split('[-–]',str(r.get('SON800')))]
    interval=[min(parts),max(parts)] if len(parts)<=2 and all(t and 30<t<95 for t in parts) else None
    return dict(zemin=(h or {}).get(field) or None if field else None,son800_sn=interval,
                pist=surface,mesafe=str(r.get('MESAFE')),kaynak='eBayi sonuç',guven='kaynak kaydı')

class History:
    def __init__(self):
        self.db=defaultdict(list)
        self.pending=[]
        self.day=None
    def add(self,key,r,c):
        day,city,_=key.split('_')
        if self.day!=day:
            if self.day and day<self.day:raise ValueError('Tarih sırası')
            for k,v in self.pending:self.db[k].append(v)
            self.pending=[];self.day=day
        d=int(r['mesafe'])
        if c.get('pist')!=r['pist'] or c.get('mesafe')!=str(d):c={}
        group=(city,r['pist'],d,r.get('grup'))
        result=dict(kayit=c,atlar={},referans='Önceki günler, aynı hipodrom, pist, mesafe ve grup')
        wins=[]
        for a in r['atlar']:
            t=seconds(a.get('DERECE'))
            if not t or not 8*t<d<23*t:continue
            result['atlar'][str(a.get('KOD'))]=dict(sn=t,ortalama_kmh=round(d*3.6/t,2),
                son_sira_kazanci=a.get('sira_kazanci') if a.get('stil')!='Yetersiz' else None,
                guven='süre kaynaktan, sıra video tahmini')
            if str(a.get('SONUC'))=='1':wins.append(t)
        for name,value in [('kazanan',wins*2 if len(wins)==1 else None),('kosu_son800',c.get('son800_sn'))]:
            if not value or not all(group):continue
            z=c.get('zemin')
            k=group+(name,None)
            kz=group+(name,z)
            self.pending.append((k,value))
            if z:self.pending.append((kz,value))
            exact=bool(z and len(self.db[kz])>=5)
            samples=self.db[kz if exact else k]
            n=len(samples)
            row=result[name]=dict(sn=value,n=n,ayni_zemin=exact,guven='yetersiz')
            if n>=5:
                lo,hi=[st.median(col) for col in zip(*samples)]
                diff=[round(value[0]-hi,2),round(value[1]-lo,2)]
                row.update(medyan_sn=[lo,hi],fark_sn=diff,guven='orta' if exact and n>=20 else 'düşük',
                           tempo='hızlı' if diff[1]<-.5 else 'yavaş' if diff[0]>.5 else 'yakın veya belirsiz')
        return result

if __name__=='__main__':
    from video_analiz import fetch
    out=Path('veri/video_analiz')
    dest=out/'tempo';dest.mkdir(exist_ok=True)
    from video_drive import in_scope
    missing=sorted({p.stem.rsplit('_',1)[0] for p in out.glob('20*_*.json') if in_scope(p.stem) and not (dest/(p.stem.rsplit('_',1)[0]+'.json')).exists()})
    for meeting in missing[:12]:
        day,city=meeting.split('_')
        try:
            raw=fetch(day,'full/'+city+'.json')
            data={str(int(r['NO'])):context(r,raw.get('hava')) for r in raw['kosular']}
            if data:(dest/(meeting+'.json')).write_text(json.dumps(data,ensure_ascii=False))
        except Exception as e:print(meeting,type(e).__name__)
