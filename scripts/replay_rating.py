import csv,gzip,math
from collections import defaultdict
from pathlib import Path
from datetime import date
import trueskill as ts

def history():
    for path in sorted((Path(__file__).resolve().parents[1]/'veri/at_gecmisi/2026').glob('*.csv.gz')):
        with gzip.open(path,'rt') as f:
            groups=defaultdict(dict)
            for r in csv.DictReader(f):
                if r['sonuc'].isdigit() and int(r['sonuc'])>0:
                    groups[r['hip'],r['kosu']][r['at']]=int(r['sonuc'])
        yield path.name[:10],groups

def update(day,groups,ratings,glicko):
    stamp=date.fromisoformat(day).toordinal()
    for row in groups.values():
        if len(row)<2:continue
        names=sorted(row)
        new=ts.rate([(ratings.get(n,ts.Rating()),) for n in names],ranks=[row[n] for n in names])
        ratings.update({n:r[0] for n,r in zip(names,new)})
        old={}
        for n in names:
            mu,rd,last=glicko.get(n,(1500,350,stamp))
            old[n]=(mu,min(350,math.sqrt(rd**2+100*(stamp-last))))
        q=math.log(10)/400
        for n,(mu,rd) in old.items():
            u=0;v=1/rd**2
            for o,(m,s) in old.items():
                if o==n:continue
                g=1/math.sqrt(1+3*(q*s/math.pi)**2)
                e=1/(1+10**(-g*(mu-m)/400))
                u+=g*((row[n]<row[o])+.5*(row[n]==row[o])-e)
                v+=q*q*g*g*e*(1-e)
            glicko[n]=(mu+q*u/v,1/math.sqrt(v),stamp)
