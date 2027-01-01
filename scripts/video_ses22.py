"""Koşu sonrası ses ve görüntü incelemesi. Onay veya tahmin üretmez."""
from collections import Counter, defaultdict
from pathlib import Path
import json, hashlib, os, re, math, io
from video22 import fields, limits, norm, read
from video_kontrol import audit
from video_yaz import API, FIELDS, get_sessions, unique

# Konu ilişkisi, tek başına ilgili grubun ölçümünü kanıtlamaz.
topics = {
    'gec_cikis': (1,17), 'geride': (2,3), 'lider': (2,3,11),
    'liderligi_aldi': (2,3,5,11,14), 'ikinci': (2,3),
    'atak': (5,13,14), 'trafik': (6,17), 'ic_kulvar': (4,15),
    'dis_kulvar': (4,15), 'fark_acti': (5,14)
}
def compare(event,runners):
    a,b=event.get('anons_baslangic'),event.get('anons_bitis')
    if not all(isinstance(t,(int,float)) and math.isfinite(t) for t in (a,b)) or not 0<=a<=b:
        return 'anons zamanı eksik',{}
    matches=[h for h in runners if str(h.get('NO'))==str(event.get('no'))]
    if len(matches)!=1:return ('görüntü bekleniyor' if not runners else 'at numarası belirsiz'),{}
    horse=matches[0]
    name=event.get('at_adayi') or event.get('at')
    if not name or norm(name)!=norm(horse.get('AD','')):return 'at adı uyuşmuyor',{}
    trace={str(t):int(v) for t,v in (horse.get('saniye_sira') or {}).items()
           if int(a)<=int(t)<=int(b) and v and int(v)>0}
    if not trace:return 'sıra eksik, ses adayı',{}
    pos={'lider':1,'liderligi_aldi':1,'ikinci':2}.get(event.get('olay'))
    if not pos:return 'sıra ile doğrulanamaz',trace
    if pos not in trace.values():return 'olası çelişki',trace
    if len(set(trace.values()))>1:return 'aralıkta sıra değişiyor',trace
    if event.get('guven')!='iki çözüm ve tam ad eşleşti':return 'sıra uyumlu, anons belirsiz',trace
    return 'sıra uyumlu',trace

def distinct(observations):
    """Aynı anonsun iki çözümünü tek say. Ham çözümler ses_analizi içinde kalır."""
    seen={}
    for obs in observations:
        e=obs['anons']
        mode=e.get('cozum')
        if (mode not in ('serbest','isim_listeli') or not e.get('iki_cozumde')
                or not e.get('at_adayi') or not str(e.get('no','')).isdigit()
                or obs['karsilastirma']=='anons zamanı eksik'
                or e['anons_baslangic']>=e['anons_bitis']):
            continue
        key=(str(e['no']),e['at_adayi'],e.get('olay'),e['anons_baslangic'],
             e['anons_bitis'],obs['karsilastirma'])
        seen.setdefault(key,[]).append(obs)
    skip=set()
    for pair in seen.values():
        if len(pair)==2 and pair[0]['anons']['cozum']!=pair[1]['anons']['cozum']:
            first,second=pair
            first['ham_anons_idleri']=[first['id'],second['id']]
            skip.add(second['id'])
    return [o for o in observations if o['id'] not in skip]

def report(key,video,sound,base):
    if sound.get('kosu',key)!=key:raise ValueError('race')
    runners=video.get('atlar',[])
    check=audit(video,base['atlar']) if runners and base.get('atlar') else {}
    groups={}
    for i,(field,limit) in enumerate(zip(fields,limits),1):
        groups[str(i)]=dict(ad=field.split(':')[0],sinir=limit,
            kismi_kontrol_gecen_at=check['gecen'][i-1] if check else None,
            ses_olaylari=[],dogrudan_sira_kontrolu=(i==3))
    observations=[]
    for e in sound.get('olaylar',[]):
        state,trace=compare(e,runners)
        refs=topics.get(e.get('olay'),())
        observations.append(dict(id=len(observations)+1,anons=e,gruplar=refs,
                                 karsilastirma=state,saniye_sira=trace))
    evidence=distinct(observations)
    for obs in evidence:
        for i in obs['gruplar']:groups[str(i)]['ses_olaylari'].append(obs['id'])
    for i,g in groups.items():
        g['ses_durumu']=('ses bekleniyor' if not sound else
            'doğrudan ses ölçütü yok' if not any(int(i) in v for v in topics.values()) else
            'ilgili anons yok' if not g['ses_olaylari'] else
            'sıra karşılaştırması' if i=='3' else 'yardımcı anons, ölçüm doğrulanmadı')
    result=dict(kosu=key,tam_analiz=False,aciklama='Anons zamanı yaklaşık. İki çözüm aynı olayın tekrarı olabilir. Sıra uyumu yalnız anons aralığı içindir. Kısmi kontroller onay değildir.',
        goruntu_var=bool(runners),ses_var=bool(sound),ses_surum=sound.get('ses_surum'),
        kontrol=check,gruplar=groups,olaylar=observations,
        ozet=dict(Counter(x['karsilastirma'] for x in evidence)),
        goruntu_analizi=video,grup_olcumleri=base,ses_analizi=sound)
    if len(evidence)<len(observations):
        result['aciklama']+=' Aynı zaman, at, olay ve karşılaştırmaya sahip iki çözüm özette ve gruplarda tek sayıldı. Ham anonslar korundu.'
    return result

def index(ro,folder):
    files=defaultdict(list)
    params=dict(q=f"'{folder}' in parents and trashed=false",fields=f'nextPageToken,incompleteSearch,files({FIELDS})',pageSize=1000)
    while True:
        r=ro.get(API,params=params,timeout=35)
        r.raise_for_status()
        page=r.json()
        if page.get('incompleteSearch'):raise ValueError('incomplete')
        for f in page['files']:files[f['name']].append(f)
        if not page.get('nextPageToken'):return files
        params['pageToken']=page['nextPageToken']

def transient(exc):
    if isinstance(exc,ValueError):return False
    if isinstance(exc,(ConnectionError,TimeoutError)):return True
    import requests
    from google.auth.exceptions import TransportError
    if isinstance(exc,(ConnectionError,TimeoutError,requests.ConnectionError,
                       requests.Timeout,requests.exceptions.ChunkedEncodingError,TransportError)):
        return True
    status=getattr(getattr(exc,'response',None),'status_code',None)
    return getattr(getattr(exc,'resp',None),'status',status) in (408,500,502,503,504)


def retry(operation,reset):
    import time
    try:
        return operation()
    except Exception as exc:
        if not transient(exc):
            raise
        print('Drive bağlantısı yenileniyor',type(exc).__name__,flush=True)
        reset()
        time.sleep(2)
        return operation()


class Writer:
    def __init__(self,rw):
        self.rw=rw
        self.client=None

    def reset(self):
        if self.client is not None:
            self.client.close()
            self.client=None

    def files(self):
        if self.client is None:
            from googleapiclient.discovery import build
            from google_auth_httplib2 import AuthorizedHttp
            import httplib2
            http=AuthorizedHttp(self.rw.credentials,http=httplib2.Http(timeout=55))
            self.client=build('drive','v3',http=http,cache_discovery=False)
        return self.client.files()

    def reserve(self):
        return self.files().generateIds(count=1,space='drive').execute(num_retries=0)['ids'][0]

    def create(self,file_id,folder,name,body):
        from googleapiclient.http import MediaIoBaseUpload
        return self.files().create(body={'id':file_id,'name':name,'parents':[folder]},
            media_body=MediaIoBaseUpload(io.BytesIO(body),mimetype='application/json'),
            fields='id').execute(num_retries=0)['id']


def archive(ro,drive,folder,files,key,body):
    digest=hashlib.sha256(body).hexdigest()
    name=f'{key}_analiz22_{digest[:16]}.json'
    def valid(x):
        return (x and x['parents']==[folder] and x['name']==name and not x['trashed']
                and int(x['size'])==len(body) and x['sha256Checksum']==digest)
    items=files.get(name,[])
    if items:
        if len(items)!=1 or not valid(items[0]):raise ValueError('conflict')
        return False

    def lookup():
        return retry(lambda: unique(ro,folder,name),ro.close)

    existing=lookup()
    if existing:
        if not valid(existing):raise ValueError('conflict')
        return False
    # Both attempts use the same Drive ID, even if the first response was lost.
    file_id=retry(drive.reserve,drive.reset)
    def upload():
        try:
            if drive.create(file_id,folder,name,body)!=file_id:
                raise ValueError('unexpected id')
        except Exception as exc:
            if not transient(exc) and getattr(getattr(exc,'resp',None),'status',None)!=409:
                raise
            drive.reset()
            saved=lookup()
            if saved is None:
                raise
            if not valid(saved) or saved['id']!=file_id:
                raise ValueError('conflict') from exc
    retry(upload,drive.reset)
    saved=lookup()
    if not valid(saved) or saved['id']!=file_id:raise ValueError('readback')
    return True


def main():
    from video_bugun import check_owner
    os.environ['AT_DRIVE_WRITER']=json.dumps({k:os.environ.pop('AT_'+k.upper()).strip() for k in ('client_id','client_secret','refresh_token')})
    ro,rw,folder=get_sessions()
    retry(lambda: check_owner(rw,folder),rw.close)
    drive=Writer(rw)
    files=retry(lambda: index(ro,folder),ro.close)
    root=Path('veri/video_analiz')
    counts=Counter()
    states=Counter()
    day=None
    from video_drive import in_scope
    for name in sorted(files):
        if not in_scope(name):continue
        if not re.fullmatch(r'20[0-9]{6}_[A-Z]{3,16}_[1-9][0-9]?[.]mp4',name):continue
        key=name[:-4]
        try:
            if len(files[name])!=1:
                counts['çakışma_bekliyor']+=1
                print('::warning::Tekil olmayan MP4 korundu',key,flush=True)
                continue
            if files[name][0]['mimeType']!='video/mp4':raise ValueError('mime')
            video=read(root/(key+'.json'))
            sound=read(Path('veri/video_ses')/(key+'.json'))
            if not video and not sound:
                counts['bekleyen']+=1
                continue
            if day!=key[:8]:
                daily=read(root/'analiz22'/(key[:8]+'.json')).get('kosular',{})
                day=key[:8]
            data=report(key,video,sound,daily.get(key,{}))
            if video:
                from video_olcum22 import measure
                for group,values in measure(key,video).items():
                    data['gruplar'][group]['kosu_sonrasi']=values
            if len(data['gruplar'])!=22 or data['tam_analiz'] is not False:
                raise ValueError('coverage')
            if video:
                from video_sonuc import winner
                result=winner(key,video,root.parent)
                if result:data['resmi_kazanan']=result
            if video and sound:
                from video_esle import match
                flags,stats=match(key,video,sound)
                if stats:
                    data['ekran_anons']=dict(at_kodlari=sorted(flags),sayim=dict(stats),kesin_kimlik=False)
            data['arsiv_video_sha256']=files[name][0]['sha256Checksum']
            body=json.dumps(data,sort_keys=True,ensure_ascii=False,allow_nan=False,separators=(',',':')).encode()
            created=archive(ro,drive,folder,files,key,body)
            counts['yeni' if created else 'mevcut']+=1
            counts['birlikte' if video and sound else 'yalnız_ses' if sound else 'yalnız_görüntü']+=1
            states.update(data['ozet'])
        except Exception as e:
            print('::warning::',key,type(e).__name__,flush=True)
            counts['hata']+=1
            if type(e).__name__ in ('RefreshError','HttpError','HTTPError'):break
    print('ARSIV22',dict(counts),dict(states))
    if counts['hata']:raise SystemExit(1)

if __name__=='__main__':main()

