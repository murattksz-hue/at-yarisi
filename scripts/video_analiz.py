'''TJK video akışından gözlem. Özel arşiv etkinse doğrulanmış geçici kopyadan oku.'''
from video_tempo import context
import datetime as dt
import json
from pathlib import Path
import re
import statistics as st
import subprocess as sp
import urllib.request
import urllib.error
import time
from http.client import IncompleteRead
import numpy as np
COLORS=np.array([[214,10,45],[10,14,182],[237,138,37],[46,169,62],[5,6,9],
 [114,10,164],[25,173,245],[89,32,30],[201,173,91],[142,126,228],[44,102,61],
 [207,19,92],[213,192,167],[136,146,54],[210,110,107],[156,215,228],[193,73,181],[223,170,198]])


def decode(path,nums):
 cmd=['ffmpeg','-nostdin','-loglevel','error','-threads','2','-filter_threads','1']
 if not str(path).startswith('https:'):cmd+=['-protocol_whitelist','file','-f','mov']
 if str(path).startswith('https:'):
  cmd+=['-protocol_whitelist','https,tls,tcp','-tls_verify','1','-rw_timeout','20000000','-f','mov']
 cmd+=['-i',str(path),'-t','300','-an','-vf','fps=12,scale=864:486','-pix_fmt','rgb24','-f','rawvideo','-']
 from video_iz import Tracker
 tr=Tracker()
 images=[]
 with sp.Popen(cmd,stdout=sp.PIPE) as proc:
  try:
   for i in range(3600):
    buf=proc.stdout.read(486*864*3)
    if not buf:break
    frame=np.frombuffer(buf,np.uint8).reshape(486,864,3)
    tr.step(i,frame[:374])
    if i%12==6:images.append(frame[374:414].copy())
   if proc.wait(timeout=30):raise ValueError('video decode')
  finally:
   if proc.poll() is None:proc.kill()
 a=np.asarray(images)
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
 return len(a),clean,tr
def measure(r,path):
 runners=[a for a in r['atlar'] if not a.get('KOSMAZ')]
 seconds,frames,tracker=decode(path,{int(a['NO']) for a in runners})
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
 return tracker,frames,records
def analyse(r,url):
    tracker,frames,records=measure(r,url)
    horses=[]
    for b in records:
        a=next(h for h in r['atlar'] if int(h['NO'])==b[2])
        row={k:a.get(k) for k in ['AD','KOD','NO','START','JOKEYADI','SONUC','GECCIKIS_BOY','DERECE','FARK','AGF1','KILO','TAKI','KGS','EKURI','BABAKODU','ANTRENORADI']}
        row.update(stil=b[6],erken=b[7],son_oncesi=b[8],son=b[9],sira_kazanci=b[10],
                   saniye_sira=b[-1],gec_lider=bool(b[8]>1 and b[9]==1) if b[8] and b[9] and b[6]!='Yetersiz' else None)
        horses.append(row)
    from video_gorsel import inspect
    motion=tracker.finish()
    motion["adaylar"]=inspect(tracker,motion,r)
    return dict(surum=2,tam_analiz=False,pist=r.get('PISTADI_TR'),mesafe=r['MESAFE'],grup=r.get('GRUP_TR'),
                okunan_saniye=len(frames),video_saniye=len(tracker.boxes),atlar=horses,
                goruntu_at_kutulari=tracker.boxes,hareket=motion,iz_surum=1)

def fetch(day,path):
    req=urllib.request.Request(f'https://ebayi.org/s/d/sonuclar/{day}/{path}',headers={'User-Agent':'Mozilla/5.0'})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req,timeout=25) as res:
                return json.load(res)
        except urllib.error.HTTPError as exc:
            if exc.code not in (408,429,500,502,503,504) or attempt==2:
                raise
            reason=str(exc.code)
        except (TimeoutError,ConnectionError,urllib.error.URLError,IncompleteRead,json.JSONDecodeError) as exc:
            if attempt==2:
                raise
            reason=type(exc).__name__
        print(f'::warning::{day}/{path} {reason}, yeniden deneniyor',flush=True)
        time.sleep(2**(attempt+1))

def drive_warning(exc):
    reason = type(exc).__name__
    for arg in exc.args:
        if isinstance(arg, dict) and arg.get('error') in (
                'unauthorized_client', 'invalid_client', 'invalid_grant', 'invalid_scope'):
            reason = arg['error']
    print('::warning::Drive aktarımı doğrulanamadı. TJK üzerinden analiz sürüyor.', reason, flush=True)


class MissingVideo(FileNotFoundError):
    """Only a confirmed HTTP 404 from the official clip URL."""


def confirmed_missing(url):
    request = urllib.request.Request(url, headers={'Range': 'bytes=0-0'})
    try:
        with urllib.request.urlopen(request, timeout=20):
            return False
    except urllib.error.HTTPError as exc:
        exc.close()
        return exc.code == 404 and exc.geturl() == url
    except (OSError, ValueError):
        return False


def read_video(race, url, key, sessions):
    if sessions:
        import tempfile
        from video_yaz import prepare
        with tempfile.TemporaryDirectory() as stage:
            try:
                path, _ = prepare(sessions, key, url, stage)
            except Exception as exc:
                # prepare runs curl only after confirming no Drive copy exists.
                if (isinstance(exc, sp.CalledProcessError) and exc.returncode == 22
                        and isinstance(exc.cmd, list) and exc.cmd[:1] == ['curl']
                        and exc.cmd[-1] == url and confirmed_missing(url)):
                    raise MissingVideo(url) from exc
                drive_warning(exc)
            else:
                data = analyse(race, path)
                data['video_kaynak'] = 'Drive'
                return data
    try:
        data = analyse(race, url)
    except ValueError as exc:
        if not sessions and str(exc) == 'video decode' and confirmed_missing(url):
            raise MissingVideo(url) from exc
        raise
    data['video_kaynak'] = 'TJK'
    return data


from video_drive import VIDEO_END, in_scope

def program_history(today,out,sessions):
    from video_program import roster,previous
    from itertools import islice
    import tempfile
    count=0
    # Share the existing eight-race batch with the historical cursor.
    failed=out/'program_deneme.json'
    seen=json.loads(failed.read_text()) if failed.exists() else {}
    seen={k:d for k,d in seen.items() if d==today.isoformat()}
    candidates=previous(today,out,roster(today))
    for key,ids in islice((p for p in candidates if in_scope(p[0]) and p[0] not in seen),4):
        seen[key]=today.isoformat()
        failed.write_text(json.dumps(seen))
        day,city,n=key.split('_')
        try:
            payload=fetch(day,'full/'+city+'.json')
            race=next(r for r in payload['kosular'] if int(r['NO'])==int(n))
            if race.get('TARIH')!=dt.datetime.strptime(day,'%Y%m%d').strftime('%d/%m/%Y'):continue
            runners=[a for a in race['atlar'] if not a.get('KOSMAZ')]
            if not ids.intersection(str(a.get('KOD')) for a in runners):continue
            from video_sonuc import restore
            restore(key,race)
            if not any(str(a.get('SONUC'))=='1' for a in runners):continue
            for field in ('VIDEO','emiVideoUrl'):
                url=(race.get(field) or '').replace('http:','https:')
                if not re.fullmatch(r'https://(video-cdn[.]tjk[.]org|tjk-vod[.]ercdn[.]net)/videoftp/[a-zA-Z0-9/_-]+[.]mp4',url):continue
                try:
                    from video_yaz import prepare
                    with tempfile.TemporaryDirectory() as tmp:
                        path,digest=prepare(sessions,key,url,tmp)
                        result=analyse(race,path)
                    if len(result['atlar'])!=len(runners) or result['video_saniye']<=0:continue
                    result.update(video_kaynak='Drive',video_sha256=digest,resmi=context(race,payload.get('hava')))
                    body=json.dumps(result,ensure_ascii=False,allow_nan=False)
                    with (out/(key+'.json')).open('x') as f:f.write(body)
                    count+=1
                    print('Program geçmişi',key,flush=True)
                    break
                except sp.CalledProcessError:continue
        except Exception as e:print('::warning::',key,type(e).__name__)
    return count

def main():
    from video_yaz import get_sessions
    try:
        sessions=get_sessions()
    except Exception as e:
        drive_warning(e)
        sessions=None
    out=Path('veri/video_analiz')
    out.mkdir(exist_ok=True,parents=True)
    today=dt.datetime.now(dt.timezone(dt.timedelta(hours=3))).date()
    errors=0
    missing=[]
    done=0
    if sessions and in_scope(today):
        try:done=program_history(today,out,sessions)
        except Exception as exc:print('::warning::Program geçmişi',type(exc).__name__)
    cursor=out/'geri_tarama.txt'
    archive=dt.date.fromisoformat(cursor.read_text().strip()) if cursor.exists() else today-dt.timedelta(days=4)
    archive=min(archive,VIDEO_END)
    dates=[today-dt.timedelta(days=i) for i in range(1,4)]
    dates.extend(archive-dt.timedelta(days=i) for i in range(5))
    retry=out/'eksik_gunler.json'
    failed=json.loads(retry.read_text()) if retry.exists() else {}
    due=sorted(d for d,t in failed.items() if in_scope(d) and t<today.isoformat())
    dates=list(dict.fromkeys(dates[:3]+[dt.date.fromisoformat(d) for d in due[:2]]+dates[3:]))
    # Today's uploader owns Drive writes. Only consume verified clips here.
    if sessions:dates.insert(0,today)
    for current in dates:
        if not in_scope(current):continue
        previous_errors=errors
        day=current.strftime('%Y%m%d')
        # A failed recent calendar must remain eligible on the next scheduled run.
        if current not in (today,archive) and (today-current).days>3 and failed.get(day)==today.isoformat():continue
        if current!=today:failed[day]=today.isoformat()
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
                payload=fetch(day,'full/'+h+'.json');races=payload['kosular']
            except Exception as exc:
                print(day,h,type(exc).__name__)
                errors+=1
                continue
            for r in races:
                target=out/f"{day}_{h}_{int(r['NO'])}.json"
                if current<today and r.get('TARIH')==current.strftime('%d/%m/%Y'):
                    from video_sonuc import restore
                    restore(target.stem,r)
                if (target.exists() and json.loads(target.read_text()).get('surum')==2) or not any(str(a.get('SONUC'))=='1' for a in r['atlar']):
                    continue
                if current==today:
                    if r.get('TARIH')!=today.strftime('%d/%m/%Y'):continue
                    from video_yaz import unique
                    try:
                        if not unique(sessions[0],sessions[2],target.stem+'.mp4'):continue
                    except Exception as exc:
                        drive_warning(exc)
                        continue
                attempted=not_found=0
                for field in ['VIDEO','emiVideoUrl']:
                    url=(r.get(field) or '').replace('http:','https:')
                    if not re.fullmatch(r'https://(video-cdn[.]tjk[.]org|tjk-vod[.]ercdn[.]net)/videoftp/[a-zA-Z0-9/_-]+[.]mp4',url):
                        continue
                    attempted+=1
                    try:
                        if current==today:
                            from video_drive import download
                            import tempfile
                            with tempfile.TemporaryDirectory() as tmpdir:
                                clip=Path(tmpdir)/(target.stem+'.mp4')
                                download(sessions[0],unique(sessions[0],sessions[2],clip.name),clip)
                                data=analyse(r,clip)
                                data['video_kaynak']='Drive'
                        else:
                            data=read_video(r,url,target.stem,sessions)
                        data['resmi']=context(r,payload.get('hava'))
                    except MissingVideo:
                        not_found+=1
                        continue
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
                    if attempted and not_found==attempted:
                        missing.append(target.stem)
                        print(f'::warning::{target.stem} TJK kaynakları 404. Analiz yapılmadı, yeniden deneme listesinde.',flush=True)
                if done>=8:
                    break
            if done>=8:
                break
        if done>=8:
            if current!=today:failed[day]=(today-dt.timedelta(days=1)).isoformat()
            break
        if errors==previous_errors:
            failed.pop(day,None)
        if current==archive:
            archive=current-dt.timedelta(days=1)
            cursor.write_text(archive.isoformat())
    retry.write_text(json.dumps(failed,sort_keys=True))
    print('Yeni kayıt',done,'Eksik',errors)
    if done and (in_scope(archive) or any(in_scope(d) and t<today.isoformat() for d,t in failed.items())):
        Path('.video-devam').touch()
    if missing:
        print('Kaynak 404:',len(missing),'Diğer hata:',errors-len(missing))
    if errors>len(missing) and not done:
        raise SystemExit(1)

if __name__=='__main__':
    main()
