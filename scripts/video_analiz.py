'''TJK video akışından gözlem. Ham medya yazılmaz, silinmez.'''
import datetime as dt
import json
from pathlib import Path
import re
import statistics as st
import subprocess as sp
import urllib.request
import numpy as np
COLORS=np.array([[214,10,45],[10,14,182],[237,138,37],[46,169,62],[5,6,9],
 [114,10,164],[25,173,245],[89,32,30],[201,173,91],[142,126,228],[44,102,61],
 [207,19,92],[213,192,167],[136,146,54],[210,110,107],[156,215,228],[193,73,181],[223,170,198]])


def decode(path,nums):
 cmd=['ffmpeg','-nostdin','-loglevel','error','-threads','2','-filter_threads','1','-skip_frame','noref']
 if str(path).startswith('https:'):
  cmd+=['-protocol_whitelist','https,tls,tcp','-tls_verify','1','-rw_timeout','20000000','-f','mov']
 cmd+=['-i',str(path),'-t','300','-an','-vf','fps=1,scale=864:486','-pix_fmt','rgb24','-f','rawvideo','-']
 images=np.frombuffer(sp.check_output(cmd,timeout=180),np.uint8).reshape(-1,486,864,3)
 a=images[:,374:414]
 if len(a)<15:raise ValueError('short')
 tiles=np.stack([a[:,8:31,x-19:x+19] for x in range(240,790,56)],axis=1)
 rgb=np.median(tiles[:,:,::2,::2],axis=(2,3))
 dist=np.linalg.norm(rgb[:,:,None]-COLORS,axis=-1)
 white=(tiles[:,:,2:-2,7:-7].min(-1)>191).sum((2,3))
 lab=np.where((dist.min(2)<31)&(white>=12)&(white<225),dist.argmin(2)+1,0)
 frames={}
 for t,line in enumerate(lab):
  pos={int(n):j+1 for j,n in enumerate(line) if n in nums}
  if len(pos)<min(4,len(nums)) or len(pos)<2 or len(pos)!=np.count_nonzero(line) or list(pos)==sorted(pos):continue
  frames[t]=pos
 clean={}
 for t,line in frames.items():
  keep={n:p for n,p in line.items() if any(n in frames.get(t+j,{}) for j in (-1,1))}
  if len(keep)>=2:clean[t]=keep
 return len(a),clean,images
def measure(r,path):
 runners=[a for a in r['atlar'] if not a.get('KOSMAZ')]
 seconds,frames,images=decode(path,{int(a['NO']) for a in runners})
 lo=min(frames,default=0);hi=max(frames,default=-1)
 records=[]
 for a in runners:
  n=int(a['NO'])
  trace={t:f[n] for t,f in frames.items() if n in f}
  def med(x,y):
   vals=[p for t,p in trace.items() if x<=t<y]
   return st.median(vals) if len(vals)>=4 else None
  early=med(lo,lo+12);late=med(hi-9,hi+1);before=med(hi-24,hi-9)
  gain=before-late if before and late else None
  tag='Yetersiz'
  if len(trace)>=15 and hi-lo>=int(r['MESAFE'])/25:
   tag='Belirsiz'
   if early==1:
    tag='Kaçak adayı' if str(a.get('SONUC'))=='1' and len(trace)>=.85*(hi-lo+1) and max(trace.values())==1 else 'Erken lider'
   elif gain!=None and gain>=3:tag='Geç atak adayı'
   elif early and early<=3:tag='Takipçi adayı'
  records.append([a['KOD'],a['AD'],n,a.get('SONUC'),a.get('AGF1'),a.get('GANYAN'),tag,early,before,late,gain,len(trace),trace])
 return images,frames,records
def visual(images):
    import torch
    from torchvision.models.detection import ssdlite320_mobilenet_v3_large, SSDLite320_MobileNet_V3_Large_Weights
    if not hasattr(visual,'model'):
        torch.set_num_threads(2)
        weights=SSDLite320_MobileNet_V3_Large_Weights.DEFAULT
        visual.horse=weights.meta['categories'].index('horse')
        visual.model=ssdlite320_mobilenet_v3_large(weights=weights).eval()
    boxes={}
    with torch.inference_mode():
        for t in range(0,len(images),3):
            x=torch.tensor(images[t,:374]).permute(2,0,1).float()/255
            y=visual.model([x])[0]
            boxes[t]=[[*b.round().int().tolist(),round(float(s),2)]
                      for b,s,c in zip(y['boxes'],y['scores'],y['labels'])
                      if int(c)==visual.horse and float(s)>=.55]
    return boxes

def analyse(r,url):
    images,frames,records=measure(r,url)
    horses=[]
    for b in records:
        a=next(h for h in r['atlar'] if int(h['NO'])==b[2])
        row={k:a.get(k) for k in ['AD','KOD','NO','START','JOKEYADI','SONUC','GECCIKIS_BOY','DERECE','FARK','AGF1','KILO','TAKI','KGS','EKURI','BABAKODU','ANTRENORADI']}
        row.update(stil=b[6],erken=b[7],son_oncesi=b[8],son=b[9],sira_kazanci=b[10],
                   saniye_sira=b[-1],gec_lider=bool(b[8]>1 and b[9]==1) if b[8] and b[9] and b[6]!='Yetersiz' else None)
        horses.append(row)
    return dict(surum=2,tam_analiz=False,pist=r.get('PISTADI_TR'),mesafe=r['MESAFE'],grup=r.get('GRUP_TR'),
                okunan_saniye=len(frames),video_saniye=len(images),atlar=horses,
                goruntu_at_kutulari=visual(images))

def fetch(day,path):
    req=urllib.request.Request(f'https://ebayi.org/s/d/sonuclar/{day}/{path}',headers={'User-Agent':'Mozilla/5.0'})
    with urllib.request.urlopen(req,timeout=25) as res:
        return json.load(res)

def main():
    out=Path('veri/video_analiz')
    out.mkdir(exist_ok=True,parents=True)
    today=dt.datetime.now(dt.timezone(dt.timedelta(hours=3))).date()
    errors=0
    done=0
    cursor=out/'geri_tarama.txt'
    archive=dt.date.fromisoformat(cursor.read_text().strip()) if cursor.exists() else today-dt.timedelta(days=4)
    dates=[today-dt.timedelta(days=i) for i in range(1,4)]
    dates.extend(archive-dt.timedelta(days=i) for i in range(5))
    retry=out/'eksik_gunler.json'
    failed=json.loads(retry.read_text()) if retry.exists() else {}
    due=sorted(d for d,t in failed.items() if t<today.isoformat())
    dates=list(dict.fromkeys(dates[:3]+[dt.date.fromisoformat(d) for d in due[:2]]+dates[3:]))
    for current in dates:
        previous_errors=errors
        if current<dt.date(2021,1,1):break
        day=current.strftime('%Y%m%d')
        if current!=archive and failed.get(day)==today.isoformat():continue
        failed[day]=today.isoformat()
        try:
            cities=fetch(day,'yarislar.json')
        except Exception as exc:
            print(day,type(exc).__name__)
            if current==archive:
                archive-=dt.timedelta(days=1)
                cursor.write_text(archive.isoformat())
            errors+=1
            continue
        for city in cities:
            h=city['KEY']
            if h not in 'ADANA ANKARA ANTALYA BURSA DIYARBAKIR ELAZIG ISTANBUL IZMIR KOCAELI SANLIURFA'.split():
                continue
            try:
                races=fetch(day,'full/'+h+'.json')['kosular']
            except Exception as exc:
                print(day,h,type(exc).__name__)
                errors+=1
                continue
            for r in races:
                target=out/f"{day}_{h}_{int(r['NO'])}.json"
                if (target.exists() and json.loads(target.read_text()).get('surum')==2) or not any(str(a.get('SONUC'))=='1' for a in r['atlar']):
                    continue
                for field in ['VIDEO','emiVideoUrl']:
                    url=(r.get(field) or '').replace('http:','https:')
                    if not re.fullmatch(r'https://(video-cdn[.]tjk[.]org|tjk-vod[.]ercdn[.]net)/videoftp/[a-zA-Z0-9/_-]+[.]mp4',url):
                        continue
                    try:
                        data=analyse(r,url)
                    except Exception as exc:
                        print(target.name,type(exc).__name__,flush=True)
                        continue
                    tmp=target.with_suffix('.tmp')
                    tmp.write_text(json.dumps(data,ensure_ascii=False,allow_nan=False))
                    check=json.loads(tmp.read_text())
                    assert len(check['atlar'])==len([a for a in r['atlar'] if not a.get('KOSMAZ')])
                    assert not check['tam_analiz'] and check['video_saniye']>0
                    tmp.replace(target)
                    print(target.name,data['okunan_saniye'],flush=True)
                    done+=1
                    break
                else:
                    errors+=1
                if done>=24:
                    break
            if done>=24:
                break
        if done>=24:
            failed[day]=(today-dt.timedelta(days=1)).isoformat()
            break
        if errors==previous_errors:
            failed.pop(day,None)
        if current==archive:
            archive=current-dt.timedelta(days=1)
            cursor.write_text(archive.isoformat())
    retry.write_text(json.dumps(failed,sort_keys=True))
    print('Yeni kayıt',done,'Eksik',errors)
    if done and archive>=dt.date(2021,1,1):
        Path('.video-devam').touch()
    if errors and not done:
        raise SystemExit(1)

if __name__=='__main__':
    main()
