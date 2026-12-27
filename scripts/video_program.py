"""Find unprocessed starts of today's runners by TJK horse ID."""
import csv,gzip,json,urllib.request
from pathlib import Path
from video22 import norm
from video_bugun import CITIES

def roster(today):
    day=today.strftime('%Y%m%d')
    def get(path):
        req=urllib.request.Request('https://ebayi.org/s/d/program/'+day+'/'+path,headers={'User-Agent':'Mozilla/5.0'})
        with urllib.request.urlopen(req,timeout=15) as res:return json.load(res)
    ids=set()
    for h in sorted({x['KEY'] for x in get('yarislar.json')}&CITIES):
        for r in get('full/'+h+'.json')['kosular']:
            if r.get('TARIH')==today.strftime('%d/%m/%Y'):
                ids.update(str(a['KOD']) for a in r['atlar'] if not a.get('KOSMAZ') and a.get('KOD'))
    return ids

def previous(today,out,ids,history=Path('veri/at_gecmisi')):
    if not ids:return
    for p in sorted(history.glob('20??/*.csv.gz'),reverse=True):
        if p.name[:10]>=today.isoformat():continue
        wanted={}
        with gzip.open(p,'rt',encoding='utf-8-sig') as f:
            for r in csv.DictReader(f):
                if r['kod'] not in ids or r['tarih']!=p.name[:10]:continue
                day=r['tarih'].replace('-','')
                city=norm(r['hip'])
                if city not in CITIES:continue
                key=f"{day}_{city}_{int(r['kosu'])}"
                if not (out/(key+'.json')).exists():wanted.setdefault(key,set()).add(r['kod'])
        yield from sorted(wanted.items(),key=lambda x:-len(x[1]))
