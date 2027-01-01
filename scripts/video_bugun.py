"""Archive today's finished races. The historical worker owns earlier dates."""
import datetime as dt
import json
import os
import re
import tempfile
import urllib.request
from pathlib import Path
from video_yaz import API, get_sessions, prepare, unique, verify

CITIES=set('ADANA ANKARA ANTALYA BURSA DIYARBAKIR ELAZIG ISTANBUL IZMIR KOCAELI SANLIURFA'.split())

def fetch(day,path):
    req=urllib.request.Request(f'https://ebayi.org/s/d/sonuclar/{day}/{path}',headers={'User-Agent':'Mozilla/5.0'})
    with urllib.request.urlopen(req,timeout=25) as r:
        return json.load(r)

def check_owner(rw,folder):
    res=rw.get(API+'/'+folder,params={'fields':'ownedByMe,permissions(type,role,emailAddress)'},timeout=25)
    res.raise_for_status()
    meta=res.json()
    perms=meta.get('permissions',[])
    if not (meta.get('ownedByMe') and len(perms)==2 and
            any(p['type']=='user' and p['role']=='owner' for p in perms) and
            any(p['type']=='user' and p['role']=='reader' and p.get('emailAddress')=='atanaliz-video@atanaliz.iam.gserviceaccount.com' for p in perms)):
        raise ValueError('folder permissions')

def archive(sessions,date):
    from video_drive import in_scope, ARCHIVE_ONLY
    if ARCHIVE_ONLY or not in_scope(date):return 0
    ro,rw,folder=sessions
    check_owner(rw,folder)
    day=date.strftime('%Y%m%d')
    cities={c['KEY'] for c in fetch(day,'yarislar.json')} & CITIES
    errors=0
    for h in sorted(cities):
        try:
            races=fetch(day,'full/'+h+'.json')['kosular']
        except Exception as e:
            print('::warning::',day,h,type(e).__name__)
            errors+=1
            continue
        for r in races:
            if r.get('TARIH')!=date.strftime('%d/%m/%Y') or not any(str(a.get('SONUC'))=='1' for a in r['atlar']):
                continue
            key=f"{day}_{h}_{int(r['NO'])}"
            name=key+'.mp4'
            try:
                item=unique(ro,folder,name)
                if item:
                    verify(item,folder,name,item['sha256Checksum'],int(item['size']))
                    continue
            except Exception as e:
                print('::warning::',name,type(e).__name__)
                errors+=1
                continue
            for field in ('VIDEO','emiVideoUrl'):
                url=(r.get(field) or '').replace('http:','https:')
                if not re.fullmatch(r'https://(video-cdn[.]tjk[.]org|tjk-vod[.]ercdn[.]net)/videoftp/[a-zA-Z0-9/_-]+[.]mp4',url):continue
                try:
                    with tempfile.TemporaryDirectory() as tmp:
                        prepare(sessions,key,url,tmp)
                    print('Drive OK',name,flush=True)
                    break
                except Exception as e:
                    print('::warning::',name,type(e).__name__,flush=True)
                    # Never retry an ambiguous upload with a second source.
                    if type(e).__name__!='CalledProcessError':
                        errors+=1
                        break
            else:
                errors+=1
                continue

    return errors

if __name__=='__main__':
    os.environ['AT_DRIVE_WRITER']=json.dumps({k:os.environ.pop('AT_'+k.upper()).strip() for k in ('client_id','client_secret','refresh_token')})
    if archive(get_sessions(),dt.datetime.now(dt.timezone(dt.timedelta(hours=3))).date()):
        raise SystemExit('Eksik kayıtlar yeniden kontrol edilecek')
