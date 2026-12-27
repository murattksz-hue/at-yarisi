"""Direct TJK -> owner Drive. Existing media are immutable."""
import hashlib,json,os,re,subprocess
from pathlib import Path
from video_drive import API,download
SCOPE='https://www.googleapis.com/auth/drive.file'
TOKEN='https://oauth2.googleapis.com/token'
FIELDS='id,name,parents,size,sha256Checksum,trashed,mimeType'
class ArchiveError(Exception): pass

def verify(item,folder,name,digest,size):
    if not (item.get('parents')==[folder] and item.get('name')==name and
            item.get('trashed') is False and item.get('mimeType')=='video/mp4' and
            item.get('sha256Checksum')==digest and int(item.get('size',-1))==size):
        raise ArchiveError('metadata')

def unique(session,folder,name):
    q=f"'{folder}' in parents and trashed=false and name='{name}'"
    r=session.get(API,params=dict(q=q,fields=f'nextPageToken,incompleteSearch,files({FIELDS})'),timeout=25)
    r.raise_for_status()
    data=r.json()
    if data.get('nextPageToken') or data.get('incompleteSearch') or len(data['files'])>1:
        raise ArchiveError('conflict')
    return next(iter(data['files']),None)

def get_sessions():
    secret=os.environ.pop('AT_DRIVE_WRITER','')
    reader=os.environ.pop('AT_DRIVE_READER','')
    folder=os.environ.pop('AT_DRIVE_FOLDER','')
    if not secret:return None
    from google.oauth2.credentials import Credentials
    from google.oauth2.service_account import Credentials as Service
    from google.auth.transport.requests import AuthorizedSession
    cfg=json.loads(secret)
    info=json.loads(reader)
    if not re.fullmatch('[A-Za-z0-9_-]+',folder) or info['token_uri']!=TOKEN:raise ArchiveError('configuration')
    ro=AuthorizedSession(Service.from_service_account_info(info,scopes=['https://www.googleapis.com/auth/drive.readonly']))
    rw=AuthorizedSession(Credentials(None,refresh_token=cfg['refresh_token'],client_id=cfg['client_id'],
                client_secret=cfg['client_secret'],token_uri=TOKEN,scopes=[SCOPE]))
    for session in (ro,rw):
        res=session.get(API+'/'+folder,params={'fields':'id,trashed,mimeType,capabilities(canAddChildren),ownedByMe'},timeout=25)
        res.raise_for_status()
        meta=res.json()
        if meta['trashed'] or meta['mimeType']!='application/vnd.google-apps.folder' or meta['id']!=folder:raise ArchiveError('folder')
        if session is rw and not (meta.get('ownedByMe') and meta['capabilities']['canAddChildren']):raise ArchiveError('access')
    return ro,rw,folder

def save(ro,rw,folder,path,name):
    size=path.stat().st_size
    with path.open('rb') as f:
        if not 100000<=size<=130000000 or f.read(8)[4:]!=b'ftyp':raise ArchiveError('invalid MP4')
        f.seek(0)
        digest=hashlib.file_digest(f,'sha256').hexdigest()
    existing=unique(ro,folder,name)
    if existing:
        verify(existing,folder,name,digest,size)
        return digest
    res=rw.get('https://www.googleapis.com/drive/v3/about',params={'fields':'storageQuota'},timeout=25)
    res.raise_for_status()
    q=res.json()['storageQuota']
    if 'limit' in q and int(q['limit'])-int(q['usage'])<1500000000+size:
        raise ArchiveError('quota')
    res=rw.post('https://www.googleapis.com/upload/drive/v3/files',
        params={'uploadType':'resumable','fields':FIELDS},json={'name':name,'parents':[folder],'mimeType':'video/mp4'},
        headers={'X-Upload-Content-Type':'video/mp4','X-Upload-Content-Length':str(size)},timeout=30,allow_redirects=False)
    res.raise_for_status()
    url=res.headers['Location']
    if not url.startswith('https://www.googleapis.com/upload/drive/v3/files'):raise ArchiveError('endpoint')
    with path.open('rb') as stream:
        upload=rw.put(url,data=stream,headers={'Content-Type':'video/mp4'},timeout=180,allow_redirects=False)
    if upload.status_code not in (200,201):raise ArchiveError('upload')
    item=upload.json()
    verify(item,folder,name,digest,size)
    check=unique(ro,folder,name)
    if not check or check['id']!=item['id']:raise ArchiveError('readback')
    verify(check,folder,name,digest,size)
    print('DRIVE_SHA256_OK',name,flush=True)
    return digest

def prepare(sessions,key,url,tmp):
    if not re.fullmatch(r'20[0-9]{6}_[A-Z]{3,16}_[1-9][0-9]?',key):raise ArchiveError('key')
    ro,rw,folder=sessions
    name=key+'.mp4'
    path=Path(tmp)/name
    current=unique(ro,folder,name)
    if current:
        if not 100000<=int(current['size'])<=130000000:raise ArchiveError('size')
        download(ro,current,path)
    else:
        if not re.fullmatch(r'https://(video-cdn[.]tjk[.]org|tjk-vod[.]ercdn[.]net)/videoftp/[a-zA-Z0-9/_-]+[.]mp4',url):
            raise ArchiveError('host')
        subprocess.run(['curl','-fsS','--retry','2','--max-time','150','--max-filesize','130000000','-o',str(path),url],check=True)
    return path,save(ro,rw,folder,path,name)
