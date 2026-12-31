"""2026 arşiv denetimi. Ham dosyalar yalnız özel Drive'da tutulur."""
import datetime as dt
import json
import os
from pathlib import Path
import re
import shutil
import subprocess as sp
import sys
import tempfile
import unicodedata
from video_bugun import check_owner, CITIES, fetch
from video_yaz import API, FIELDS, get_sessions, save, unique, verify

TODAY = dt.datetime.now(dt.timezone(dt.timedelta(hours=3))).date()
KEY = r'2026[0-9]{4}_[A-Z]{3,16}_[1-9][0-9]?'
URL = r'https://(video-cdn[.]tjk[.]org|tjk-vod[.]ercdn[.]net)/videoftp/[a-zA-Z0-9/_-]+[.]mp4'
ROOT = Path('veri')


def note(*args):
    print(*args)
    with open(os.environ['GITHUB_STEP_SUMMARY'], 'a') as stream:
        print('-', *args, file=stream)


def runs(wf):
    repo = os.environ['GITHUB_REPOSITORY']
    return json.loads(sp.check_output(['gh','api',
        f'repos/{repo}/actions/workflows/{wf}.yml/runs?per_page=30']))['workflow_runs']


def status():
    for wf in ('video-ses','video-analiz','video-ses22'):
        history = runs(wf)
        last = history[0]
        note(wf, last['id'], last['conclusion'] or last['status'],
             'aktif/bekleyen', sum(r['status'] != 'completed' for r in history))
        if last['conclusion'] == 'failure':
            jobs = json.loads(sp.check_output(['gh','api',
                f"repos/{os.environ['GITHUB_REPOSITORY']}/actions/runs/{last['id']}/jobs"]))
            for job in jobs['jobs']:
                for step in job['steps']:
                    if step['conclusion'] == 'failure':
                        note(wf, 'başarısız adım', step['number'], 'deneme', last['run_attempt'])
    for kind in ('ses','analiz'):
        keys = {p.stem for p in (ROOT / ('video_'+kind)).glob('2026*.json')
                if re.fullmatch(KEY,p.stem)}
        if kind == 'ses':
            sound = keys
        else:
            note('GitHub 2026 spiker', len(sound), 'görüntü', len(keys), 'ortak', len(sound & keys))


def calendar():
    items = set()
    for p in (ROOT/'sonuc').glob('2026-??-??_*.csv'):
        date, city = p.stem.split('_',1)
        if dt.date.fromisoformat(date) >= TODAY:
            continue
        city = unicodedata.normalize('NFKD', city.upper()).encode('ascii','ignore').decode()
        if city in CITIES:
            for n in re.findall(r'(?m)^([1-9][0-9]?)[.] Ko[sş]u\s*:', p.read_text(encoding='utf-8-sig')):
                items.add(date.replace('-','')+'_'+city+'_'+n)
    return items


def sources(day,city):
    date = dt.datetime.strptime(day,'%Y%m%d')
    rows = fetch(day,'full/'+city+'.json')['kosular']
    return {f"{day}_{city}_{int(r['NO'])}": [r.get('VIDEO'),r.get('emiVideoUrl')]
            for r in rows if r['TARIH']==date.strftime('%d/%m/%Y')
            and any(str(a.get('SONUC'))=='1' for a in r['atlar'])}


def sync(sessions,files):
    ro,rw,folder = sessions
    items = calendar()
    archived = {name[:-4] for name in files if re.fullmatch(KEY+r'[.]mp4',name)
                and name[:8]<TODAY.strftime('%Y%m%d')}
    note('Sonuç CSV dışında arşivde bulunan',len(archived-items))
    items.update(archived)
    urls = {}
    for n in range(21,32):
        if dt.date(2026,12,n) >= TODAY:
            break
        day = f'202612{n}'
        if not any(k.startswith(day) for k in items):
            try:
                for city in sorted({c['KEY'] for c in fetch(day,'yarislar.json')} & CITIES):
                    urls.update(sources(day,city))
            except Exception:
                note('Ek takvim doğrulanamadı',day)
    items.update(urls)
    missing = sorted(k for k in items if k+'.mp4' not in files)
    extra = {k for k in items if '_DIYARBAKIR_' in k}
    note('Takvim ve arşiv',len(items-extra),'gün',len({k[:8] for k in items}),
         'eksik MP4',len(set(missing)-extra),'ayrıca Diyarbakır',len(extra),'eksik',len(extra & set(missing)))
    attempted = set()
    sent = 0
    # Two empty link fields in the original 2026 calendar. Recheck on each pass.
    absent = {'20260820_KOCAELI_9','20260709_ANKARA_7','20260403_IZMIR_9'}
    for k in missing:
        if sent >= 40 or shutil.disk_usage(tempfile.gettempdir()).free < 630000000:
            break
        day,city,_ = k.split('_')
        if k not in urls:
            if (day,city) in attempted:
                continue
            attempted.add((day,city))
            try:
                urls.update(sources(day,city))
            except Exception:
                note('Kaynak yok (ilk takvim)' if k in absent else 'Kaynağa erişilemedi',k)
                continue
        candidates = [(u or '').replace('http:', 'https:',1) for u in urls.get(k,[])]
        links = [u for u in candidates if re.fullmatch(URL,u)]
        if not links:
            note('Kaynak yok',k)
            continue
        if not shutil.which('ffmpeg') or not shutil.which('ffprobe'):
            raise RuntimeError('ffmpeg')
        name = k+'.mp4'
        with tempfile.TemporaryDirectory() as tmp:
            for i,url in enumerate(links):
                path = Path(tmp)/str(i)
                try:
                    sp.run(['curl','-fsS','--retry','2','--max-time','150','--max-filesize',
                            '130000000','-o',str(path),url],check=True)
                    streams = json.loads(sp.check_output(['ffprobe','-v','error','-show_entries',
                        'stream=codec_type,duration','-of','json',str(path)]))['streams']
                    types = {s['codec_type'] for s in streams if float(s.get('duration',0))>0}
                    if 'video' not in types:
                        raise ValueError('video')
                    sp.run(['ffmpeg','-v','error','-xerror','-threads','1','-i',str(path),
                        '-map','0:v:0','-map','0:a:0?','-f','null','-'],check=True,timeout=150)
                except (sp.SubprocessError,ValueError,KeyError) as exc:
                    if isinstance(exc,sp.CalledProcessError) and exc.cmd[0]=='curl':
                        note('İndirme hatası',k,exc.returncode)
                    else:
                        note('Bozuk veya okunamayan kayıt',k)
                    continue
                if 'audio' not in types:
                    note('Ses akışı yok',k)
                check_owner(rw,folder)
                if unique(ro,folder,name):
                    break
                digest = save(ro,rw,folder,path,name)
                item = unique(ro,folder,name)
                res = ro.get(API+'/'+item['id'],params={'fields':FIELDS},timeout=30)
                res.raise_for_status()
                verify(res.json(),folder,name,digest,path.stat().st_size)
                files[name] = [item]
                sent += 1
                break
    note('Yeni doğrulanmış video',sent)


def resume():
    # Successful producers already chain the next job. Do not compete with them.
    def api(path,*args):
        return sp.check_output(['gh','api','repos/'+os.environ['GITHUB_REPOSITORY']+
                                '/actions/'+path,*args],stderr=sp.DEVNULL)
    for wf in ('video-analiz','video-ses','video-ses22'):
        if not Path(os.environ['RUNNER_TEMP'],wf+'.missing').exists():
            continue
        history = runs(wf)
        if len(history)<2 or any(r['status']!='completed' for r in history):
            continue
        last,previous = history[:2]
        if (last['conclusion']!='failure' or previous['conclusion']!='success'
                or last['run_attempt']!=1 or last['head_branch']!=os.environ['GITHUB_REF_NAME']):
            continue
        if wf=='video-ses22' and any(any(r['status']!='completed' for r in runs(p))
                                     for p in ('video-analiz','video-ses')):
            continue
        jobs = json.loads(api(f"runs/{last['id']}/jobs"))['jobs']
        failed = [j for j in jobs if j['conclusion']=='failure']
        if len(failed)!=1:
            continue
        job = failed[0]['id']
        log = api(f'jobs/{job}/logs').decode(errors='replace').lower()
        if re.search('quota|permission denied|forbidden|rate limit|billing|access denied|unauthorized|insufficient|storage full',log):
            continue
        if not re.search('connection reset by peer|readtimedout|readtimeout|temporary failure in name resolution|502 bad gateway|503 service unavailable|504 gateway timeout',log):
            continue
        if any(json.loads(api(f'workflows/{wf}.yml/runs?status={state}&per_page=1'))['total_count']
               for state in ('in_progress','queued','waiting','pending','requested')):
            continue
        fresh = runs(wf)[0]
        if fresh['id']==last['id'] and fresh['conclusion']=='failure' and fresh['run_attempt']==1:
            api(f'jobs/{job}/rerun','--method','POST')
            note(wf,'geçici hata için tek tekrar',job)
            break


def coverage(ro,files):
    from video_drive import download
    videos, texts, latest = set(), set(), {}
    conflicts = 0
    for name, rows in files.items():
        if re.fullmatch(KEY+r'[.]mp4',name):
            if len(rows)!=1 or rows[0]['mimeType']!='video/mp4':
                conflicts += 1
            else:
                videos.add(name[:-4])
        if len(rows)!=1:
            continue
        if m := re.fullmatch('('+KEY+r')_[0-9]+[.]txt',name):
            texts.add(m[1])
        if m := re.fullmatch('('+KEY+r')_analiz22_([0-9a-f]{16})[.]json',name):
            row = rows[0]
            if row.get('sha256Checksum','').startswith(m[2]):
                latest.setdefault(m[1],row)  # createdTime desc
    common = videos & latest.keys()
    sound,visual = [{p.stem for p in (ROOT/name).glob('2026*.json')} for name in ('video_ses','video_analiz')]
    for wf,missing in [('video-ses',videos-sound),('video-analiz',videos-visual),
                       ('video-ses22',(videos & (sound | visual))-latest.keys())]:
        if missing:
            Path(os.environ['RUNNER_TEMP'],wf+'.missing').touch()
            note(wf,'eksik dosya',len(missing))
    note('Drive 2026 tekil MP4',len(videos),'çakışan veya hatalı',conflicts,
         'numaralı metin',len(texts),'analiz22',len(latest),'üçü ortak',len(common & texts))
    # Rotate through the latest immutable versions without caching private files publicly.
    bucket = int(os.environ['GITHUB_RUN_NUMBER']) % 48
    partial, full, checked, invalid = set(),0,0,0
    import hashlib
    for k in sorted(common):
        if int(hashlib.sha256(k.encode()).hexdigest(),16)%48 != bucket:
            continue
        item = latest[k]
        try:
            if not 0<int(item['size'])<10000000:
                raise ValueError('size')
            with tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp)/'data'
                download(ro,item,path)
                data = json.loads(path.read_bytes())
            groups = data['gruplar']
            if data['kosu']!=k or data['arsiv_video_sha256']!=files[k+'.mp4'][0]['sha256Checksum']:
                raise ValueError('source')
            if set(groups)!={str(i) for i in range(1,23)}:
                raise ValueError('groups')
            passed = {g for g,v in groups.items() if (v.get('kismi_kontrol_gecen_at') or 0)>0}
            partial.update(passed)
            checked += 1
            if data.get('tam_analiz') is True and all(g.get('tam_analiz') is True for g in groups.values()):
                full += 1
        except (KeyError,TypeError,ValueError):
            invalid += 1
    note('Bu tur bölüm',bucket+1,'/ 48, içerik kontrolü',checked,'uyumsuz',invalid,
         'en az bir atı kısmi kontrolden geçen grup',len(partial),'/ 22, tam analizli koşu',full)


def index(ro,folder):
    files = {}
    params = dict(q=f"'{folder}' in parents and trashed=false",pageSize=1000,
                  orderBy='createdTime desc',fields=f'nextPageToken,incompleteSearch,files({FIELDS})')
    while True:
        response = ro.get(API,params=params,timeout=60)
        response.raise_for_status()
        page = response.json()
        if page.get('incompleteSearch'):
            raise ValueError('incomplete')
        for row in page['files']:
            files.setdefault(row['name'],[]).append(row)
        if not page.get('nextPageToken'):
            return files
        params['pageToken'] = page['nextPageToken']


def main():
    if sys.argv[1:] == ['devam']:
        resume()
        return
    if sys.argv[1:] == ['durum']:
        status()
        return

    os.environ['AT_DRIVE_WRITER'] = json.dumps({k:os.environ.pop('AT_'+k.upper()).strip()
        for k in ('client_id','client_secret','refresh_token')})
    sessions = get_sessions()
    ro,rw,folder = sessions
    check_owner(rw,folder)
    files = index(ro,folder)
    check_owner(rw,folder)
    sync(sessions, files)
    coverage(ro,files)


if __name__ == '__main__':
    try:
        main()
    except Exception as error:
        print('::error::Denetim tamamlanamadı',type(error).__name__,
              getattr(getattr(error,'response',None),'status_code',''))
        sys.exit(1)
