"""Follow the downloaded four-second strips. Times refer to video, not start."""
import csv,gzip,json,sys,time,os
from datetime import datetime
from pathlib import Path
from functools import lru_cache
from statistics import median
import numpy as np
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]/'veri/arsiv/ebayi'
COLORS=np.array([[214,10,45],[10,14,182],[237,138,37],[46,169,62],[5,6,9],
 [114,10,164],[25,173,245],[89,32,30],[201,173,91],[142,126,228],[44,102,61],
 [207,19,92],[213,192,167],[136,146,54],[210,110,107],[156,215,228],[193,73,181],[223,170,198]])

def decode(path,numbers):
    a=np.asarray(Image.open(path).convert('RGB')).reshape(50,40,864,3)
    tiles=np.stack([a[:,8:31,x-19:x+19] for x in range(240,790,56)],axis=1)
    rgb=np.median(tiles[:,:,::2,::2],axis=(2,3))
    dist=np.linalg.norm(rgb[:,:,None]-COLORS,axis=-1)
    white=(tiles[:,:,2:-2,7:-7].min(-1)>191).sum((2,3))
    valid=(dist.min(2)<31)&(white>=12)&(white<225)
    labels=np.where(valid,dist.argmin(2)+1,0)
    frames={}
    for t,line in enumerate(labels):
        if t<3:continue
        pos={int(n):j+1 for j,n in enumerate(line) if n in numbers}
        # Ignore starting grids, duplicate bibs and unsupported graphics.
        if len(pos)<4 or len(pos)!=np.count_nonzero(line) or list(pos)==sorted(pos):continue
        frames[t]=pos
    # Reject isolated colour matches.
    return {t:{n:p for n,p in line.items() if any(n in frames.get(t+j,{}) for j in (-1,1))}
            for t,line in frames.items()}

def describe(seq,finish,metres):
    seen=[p for p in seq if p]
    if len(seen)<6 or len(seq)*4<metres/25:return 'Yetersiz',None,None
    first=[p for p in seq[:4] if p]
    early=median(first) if len(first)>=3 else None
    end=[p for p in seq[-3:] if p]
    before=[p for p in seq[-7:-3] if p]
    gain=median(before)-median(end) if len(before)>=2 and len(end)>=2 else None
    if early==1:
        if finish=='1' and len(seen)>=.85*len(seq) and max(seen)==1:return 'Kaçak adayı',early,gain
        return 'Erken lider',early,gain
    if gain is not None and gain>=3:return 'Geç atak adayı',early,gain
    if early is not None and early<=3:return 'Takipçi adayı',early,gain
    return 'Belirsiz',early,gain

@lru_cache(12)
def archive(path):
    with gzip.open(path) as f:return json.load(f)['kosular']

def analyse(folder,i,row,status):
    date,city,no,kind,m,surface=row[:6]
    d=datetime.strptime(date,'%d/%m/%Y').strftime('%Y%m%d')
    race=next(r for r in archive(ROOT/f'{d}_{city}.json.gz') if str(r['NO'])==no)
    assert (race.get('VIDEO') or '')==row[7]
    runners=[a for a in race['atlar'] if not a.get('KOSMAZ')]
    numbers={int(a['NO']) for a in runners}
    assert len(numbers)==len(runners)
    frames=decode(folder/'pilot'/f'{i}.jpg',numbers) if status=='İşlendi' else {}
    ticks=list(range(min(frames),max(frames)+1)) if frames else []
    result=[]
    for a in runners:
        n=int(a['NO'])
        seq=[frames.get(t,{}).get(n) for t in ticks]
        finish=str(a.get('SONUC',''))
        style,early,gain=describe(seq,finish,int(m))
        result.append([i,d,city,no,kind,m,surface,a['KOD'],a['AD'],n,a.get('JOKEYADI',''),finish,
          style,early,gain,sum(bool(p) for p in seq),status,
          ' '.join(f'{4*t+2}s={p or "?"}' for t,p in zip(ticks,seq))])
    return result

def main(folder,watch):
    source=list(csv.reader((folder/'Handikap-video.csv').open(encoding='utf-8-sig'),delimiter=';'))[1:]
    output=folder/'Tum-atlar.csv'
    completed=set()
    if output.exists():
        with output.open(encoding='utf-8-sig') as f:
            completed={int(r['ID']) for r in csv.DictReader(f,delimiter=';')}
    with output.open('a',encoding='utf-8-sig') as f:
        w=csv.writer(f,delimiter=';')
        if not completed:w.writerow('ID Tarih Hipodrom Koşu Sınıf Mesafe Pist Kod At No Jokey Sonuç Stil İlk_sıra_medyanı Geç_sıra_kazancı Görünen_kare Video Video_saniyesi_ve_sıra'.split())
        while True:
            for line in (folder/'pilot/log.tsv').read_text().splitlines():
                if '\t' not in line:continue
                key,status=line.split('\t',1)
                i=int(key)
                if i in completed:continue
                try:batch=analyse(folder,i,source[i],status)
                except Exception as exc:
                    print(i,repr(exc),flush=True);continue
                w.writerows(batch);f.flush();completed.add(i)
            if not watch or len(completed)==len(source):break
            time.sleep(15)
if __name__=='__main__':main(Path(sys.argv[1]),'--watch' in sys.argv)
