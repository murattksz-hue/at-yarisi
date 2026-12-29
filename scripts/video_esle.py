"""Attach time-aligned announcements to race entries. A rank is not a bounding box."""
from collections import Counter
import math
groups=[{'lider','liderligi_aldi','ikinci'},{'atak','fark_acti'},{'gec_cikis','geride'},{'ic_kulvar','dis_kulvar'}]
def match(key,video,sound):
    flags={};counts=Counter()
    if sound.get('kosu',key)!=key:return {},Counter({'wrong_race':1})
    runners=video.get('atlar',[])
    for e in sound.get('olaylar',[]):
        roster=[a for a in runners if str(a.get('NO'))==str(e.get('no'))]
        if len(roster)!=1:continue
        a=roster[0];code=str(a.get('KOD',''))
        if not code.isdigit() or e.get('at_adayi',e.get('at'))!=a.get('AD'):continue
        kind=e['olay']
        rank={'lider':1,'liderligi_aldi':1,'ikinci':2}.get(kind)
        lo,hi=e.get('anons_baslangic'),e.get('anons_bitis')
        if not all(isinstance(t,(int,float)) and math.isfinite(t) for t in (lo,hi)) or not 0<=lo<=hi:continue
        exact=e.get('isim_benzerligi')==1 and e.get('iki_cozumde')
        paired=e.get('ortak_isim_puani')
        if paired is not None:
            exact=bool(e.get('iki_cozumde') and .90<=paired<=1)
            if exact and paired<1:counts['phonetic']+=1
        if rank:
            times={int(t) for b in runners for t in b.get('saniye_sira',{}) if int(lo)<=int(t)<=int(hi)}
            support=set()
            conflict=False
            for t in times:
                ids=[b['KOD'] for b in runners if b.get('saniye_sira',{}).get(str(t))==rank]
                pos=a.get('saniye_sira',{}).get(str(t))
                if ids==[a['KOD']]:support.add(t)
                elif pos or ids:conflict=True
            if conflict:
                counts['conflict']+=1
                continue
            if support and exact:counts['both']+=1
            if not exact and (paired is None or paired>=.79) and any(t+1 in support for t in support) and (e.get('iki_cozumde') or e.get('isim_benzerligi')==1):
                counts['recovered']+=1
                exact=True
        if not exact:continue
        for i,g in enumerate(groups):
            if kind in g:flags[code]=flags.get(code,0)|(1<<i)
    return flags,counts
"""Build per-start evidence from 22-group records. No anonymous tracks."""
import csv,json,sys,math,re
from pathlib import Path
import sqlite3
def value(a,g,k):
    x=a.get(str(g),{}).get(k)
    if x is None:return None
    try:
        v=float(x)
        if math.isfinite(v):return int(v) if v.is_integer() else round(v,4)
    except (TypeError,ValueError):pass
def features(a):
    def val(g,k):return value(a,g,k)
    late=re.search(r'\d+',str(a.get('1',{}).get('gec_cikis_boy','')))
    return [int(late[0]) if late else None,val(7,'jokey_uyumu'),val(10,'dusuk_agf_ilk3'),
            val(11,'tempo_lider_adet'),val(12,'rakip_ortalama'),val(14,'yeniden_lider'),
            val(16,'onceki_uc_sira_iyilesme'),val(22,'p'),val(21,'agf'),val(5,'son_kazanc')]

def publish(out,root,encode):
    import hashlib
    dest=root/'detay'
    dest.mkdir(exist_ok=True)
    import gzip
    from video_sonuc import norm
    classes={}
    for path in (out.parent/'at_gecmisi').glob('20??/*.csv.gz'):
        if not (root/(path.name[:7].replace('-','')+'.json')).exists():continue
        with gzip.open(path,'rt',encoding='utf-8-sig') as stream:
            for r in csv.DictReader(stream):
                classes[r['tarih'].replace('-','')+'_'+norm(r['hip'])+'_'+r['kosu']]=r['tur']
    index={}
    for month in sorted(root.glob('20????.json')):
        details={}
        for f in sorted((out/'analiz22').glob(month.stem+'??.json')):
            for key,r in json.loads(f.read_bytes())['kosular'].items():
                if not key.startswith(f.stem+'_'):continue
                by_id={i:features(a) for i,a in r['atlar'].items() if i.isdigit()}
                sound=out.parent/'video_ses'/(key+'.json')
                video=out/(key+'.json')
                flags=None
                if sound.exists() and video.exists():
                    flags,_=match(key,json.loads(video.read_bytes()),json.loads(sound.read_bytes()))
                details[key]=[by_id,flags,classes.get(key)]
        b=encode(details)
        (dest/month.name).write_bytes(b)
        index[month.stem]=hashlib.sha256(b).hexdigest()
    (dest/'index.json').write_bytes(encode(index))
