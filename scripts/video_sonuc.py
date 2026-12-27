"""Resolve published winners independently from the visible finish or announcement."""
import csv,datetime,re
from functools import lru_cache
from pathlib import Path
def norm(s):
    return ' '.join(s.upper().translate(str.maketrans('İŞÜÖÇĞ','ISUOCG')).split())
cities={norm(h):h for h in 'İstanbul Ankara Antalya Şanlıurfa Diyarbakır İzmir Elazığ Bursa Kocaeli Adana'.split()}
@lru_cache(32)
def official(base,day,city):
    date=datetime.datetime.strptime(day,'%Y%m%d').date()
    path=base/'sonuc'/f'{date}_{cities[city]}.csv'
    if not path.is_file():return {}
    with path.open(encoding='utf-8-sig',errors='replace') as fp:
        rows=csv.reader(fp,delimiter=';')
        head=next(rows,[])
        if len(head)<3 or norm(head[0])!=city or head[2].strip()!=date.strftime('%d/%m/%Y'):return {}
        out={};n=None
        for row in rows:
            if not row:continue
            match=re.match(r'^(\d+)\. KOSU',norm(row[0]))
            if match:n=match[1]
            elif n and row[0]=='1' and len(row)>12 and row[12].strip():
                out.setdefault(n,[]).append((norm(row[1]),row[9].split('-')[0].strip()))
        return out

def winner(key,video,base=Path('veri')):
    day,city,n=key.split('_')
    runners=video.get('atlar',[])
    won=[a for a in runners if str(a.get('SONUC'))=='1']
    if len(won)>1:return None
    lines=official(base,day,city).get(n,[]) if city in cities else []
    if lines:
        if len(lines)!=1:return None
        name,gate=lines[0]
        matched=[a for a in runners if a.get('AD') and (name+' ').startswith(norm(a['AD'])+' ') and str(a.get('START'))==gate]
        if len(matched)!=1 or (won and won!=matched):return None
        if str(matched[0].get('SONUC') or '') not in ('','1'):return None
        horse=matched[0];source='TJK'
    elif won:
        horse=won[0];source='eBayi'
    else:return None
    if not str(horse.get('KOD','')).isdigit() or not horse.get('NO'):return None
    return dict(kod=str(horse['KOD']),no=str(horse['NO']),ad=horse['AD'],kaynak=source)

def restore(key,race):
    """Only repair a missing winner. Never change a reported placing."""
    if any(str(a.get('SONUC'))=='1' for a in race.get('atlar',[])):return
    result=winner(key,race)
    if not result:return
    for a in race['atlar']:
        if str(a.get('KOD'))==result['kod'] and str(a.get('NO'))==result['no']:
            a['SONUC']='1'
            return
