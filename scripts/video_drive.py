"""Read private race clips. Never grant write access or commit raw media."""
import os,re,json,hashlib,tempfile
from pathlib import Path

# Geçici çalışma kapsamı. Eski arşivi ve tarama konumunu koru.
from datetime import date

# Yalnız arşivdeki videoları işle. Yeni TJK videoları elle açılana kadar bekler.
ARCHIVE_ONLY = True
VIDEO_START = date(2025,12,21)
VIDEO_END = date(2026,12,31)

def in_scope(key):
    try:
        day=key if isinstance(key,date) else date.fromisoformat(str(key)[:8])
    except ValueError:
        return False
    return VIDEO_START<=day<=VIDEO_END

API='https://www.googleapis.com/drive/v3/files'
def select(session,folder,out):
    if not re.fullmatch('[A-Za-z0-9_-]+',folder):raise ValueError('folder')
    params=dict(q=f"'{folder}' in parents and trashed=false and mimeType='video/mp4'",
                fields='nextPageToken,files(id,name,size,sha256Checksum)',pageSize=1000)
    files={}
    while True:
        resp=session.get(API,params=params,timeout=25)
        resp.raise_for_status()
        page=resp.json()
        for item in page['files']:
            name=item['name']
            if not in_scope(name):continue
            if not re.fullmatch(r'20[0-9]{6}_[A-Z]{3,16}_[1-9][0-9]?\.mp4',name):continue
            files[name]=item if name not in files else None
        if not page.get('nextPageToken'):break
        params['pageToken']=page['nextPageToken']
    for name,item in sorted(files.items(),reverse=True):
        if item and 0<int(item['size'])<=130000000 and item.get('sha256Checksum') and not (out/(name[:-4]+'.json')).exists():
            yield item

def download(session,item,path):
    n=int(item['size'])
    digest=hashlib.sha256()
    with session.get(API+'/'+item['id'],params={'alt':'media'},stream=True,timeout=45) as res:
        res.raise_for_status()
        with path.open('xb') as f:
            for chunk in res.iter_content(1024*1024):
                n-=len(chunk)
                if n<0:raise ValueError('size')
                digest.update(chunk)
                f.write(chunk)
    if n or digest.hexdigest()!=item['sha256Checksum']:raise ValueError('checksum')

def run():
    from google.oauth2.service_account import Credentials
    from google.auth.transport.requests import AuthorizedSession
    from video_analiz import fetch,analyse,context
    config=json.loads(os.environ.pop('AT_DRIVE_READER'))
    info=config
    if info['token_uri']!='https://oauth2.googleapis.com/token':raise ValueError('token endpoint')
    session=AuthorizedSession(Credentials.from_service_account_info(info,scopes=['https://www.googleapis.com/auth/drive.readonly']))
    out=Path('veri/video_analiz')
    out.mkdir(exist_ok=True,parents=True)
    count=0
    for item in select(session,os.environ['AT_DRIVE_FOLDER'],out):
        key=item['name'][:-4]
        day,city,no=key.split('_')
        try:
            payload=fetch(day,'full/'+city+'.json')
            race=next(r for r in payload['kosular'] if int(r['NO'])==int(no))
            if not any(str(a.get('SONUC'))=='1' for a in race['atlar']):continue
            with tempfile.TemporaryDirectory() as tmp:
                path=Path(tmp)/'race.mp4'
                download(session,item,path)
                data=analyse(race,path)
            if data['tam_analiz'] or data['video_saniye']<=0 or len(data['atlar'])!=sum(not a.get('KOSMAZ') for a in race['atlar']):raise ValueError('coverage')
            data['resmi']=context(race,payload.get('hava'))
            data['video_kaynak']='Drive'
            target=out/(key+'.json')
            tmp=target.with_suffix('.drive-tmp')
            tmp.write_text(json.dumps(data,allow_nan=False))
            if not target.exists():tmp.replace(target)
            count+=1
            if count>=2:break
        except Exception as exc:print('Drive incelemesi gerekli',key,type(exc).__name__)
    print('Drive yeni kayıt',count)
if __name__=='__main__':
    try:run()
    except Exception as e:
        print('::warning::Drive erişimi kontrol edilmeli',type(e).__name__)
        raise SystemExit(1)
