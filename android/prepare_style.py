"""Build dated form and video evidence for the experimental ranking."""
import csv,gzip,json,sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

root=Path(__file__).resolve().parent
data=root.parent/'veri'
history=defaultdict(list)
ids=defaultdict(set)
observations=defaultdict(list)
names={}
for path in sorted(data.glob('at_gecmisi/*/*.csv.gz')):
    with gzip.open(path,'rt') as f:
        for row in csv.DictReader(f):
            code=row['kod']
            if not code: continue
            ids[row['at']].add(code)
            names[code]=row['at']
            rank=int(row['sonuc']) if row['sonuc'].isdigit() else 0
            history[code].append([int(row['tarih'].replace('-','')),rank])
last=path.name[:10]
with open(sys.argv[1],encoding='utf-8-sig') as f:
    video=list(csv.DictReader(f,delimiter=';'))
if video and 'Stil' in video[0]:
    tags={'Kaçak adayı':'kaçak','Erken lider':'ön','Geç atak adayı':'atak','Takipçi adayı':'takip','Belirsiz':'belirsiz'}
    seen=set()
    for v in video:
        code=v['Kod']
        if code not in history or v['Stil'] not in tags:continue
        key=(v['ID'],code)
        assert key not in seen
        seen.add(key)
        observations[code].append([int(v['Tarih']),tags[v['Stil']],v['Jokey'],v['Video_saniyesi_ve_sıra'],v['Sonuç'],v['Pist'],v['Mesafe']])
    for marks in observations.values():marks.sort(reverse=True)
else:
    for v in video:
        if not v.get('Lider_numarası'):continue
        date=datetime.strptime(v['Tarih'],'%d/%m/%Y').strftime('%Y%m%d')
        path=data/'arsiv/ebayi'/f"{date}_{v['Hipodrom']}.json.gz"
        with gzip.open(path) as f:
            race=next(r for r in json.load(f)['kosular'] if str(r['NO'])==v['Koşu'])
        if race['VIDEO']!=v['Video']:continue
        leaders=[s.split('=')[1] for s in v['Lider_numarası'].split(' / ')]
        if len(leaders)<8:continue
        for a in race['atlar']:
            code=str(a.get('KOD'))
            if code not in history or a.get('KOSMAZ'):continue
            number=str(a['NO'])
            if number==v['Numara'] and v['Aday']=='Geç atak adayı':style='atak'
            elif number==v['Numara'] and v['Aday']=='Kaçak adayı':style='kaçak'
            elif leaders[:4].count(number)>=3 and number in leaders[5:] and len(set(leaders))>1:style='ön'
            else:continue
            observations[code].append([int(date),style])
out=dict(last=last,history=history,video=observations,ids={n:next(iter(c)) for n,c in ids.items() if len(c)==1})
(root/'web/style-data.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')))
with open(sys.argv[2],'w',encoding='utf-8-sig') as f:
    w=csv.writer(f,delimiter=';')
    w.writerow(['At','Kod','Start','Galibiyet','İlk 3','Son 6 sıra (0 sırasız)','Kaçak adayı','Önde giden aday','Geç atak adayı','Son kayıt'])
    for code,starts in sorted(history.items(),key=lambda x:names[x[0]]):
        ranks=[r for d,r in starts]
        marks=[v[1] for v in observations.get(code,[])]
        w.writerow([names[code],code,len(ranks),ranks.count(1),sum(0<r<=3 for r in ranks),' / '.join(map(str,ranks[-6:])),*[marks.count(s) for s in ('kaçak','ön','atak')],starts[-1][0]])
print(last,len(history),len(video),len(observations),sum(map(len,history.values())))
