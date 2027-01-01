from pathlib import Path
import json,random
import numpy as np
from video_ses import norm,identify
from video_iz import overlap,camera
from video_ses import _identify
from collections import Counter
random.seed(4)
c=Counter()
for file in sorted(Path('veri/video_analiz').glob('2026*_*.json'))[::45]:
    r=json.loads(file.read_bytes())
    roster={int(a['NO']):a for a in r['atlar'] if str(a.get('NO')).isdigit()}
    for n,a in roster.items():
        name=norm(a['AD']).replace(' ','')
        if len(name)<4:continue
        i=random.randint(0,len(name)-2)
        for token in (name,name[:i]+name[i+2:],name[:i]+'xx'+name[i+2:],name[:i]+name[i+1:],name[:i]+name[i+1]+name[i]+name[i+2:]):
            tokens=[token,'lider','durumda']
            old=_identify(tokens,roster,n)
            new=identify(tokens,roster,n)
            for j in roster:
                if j!=n:
                    if identify(tokens,roster,j) and not _identify(tokens,roster,j):c['false']+=1
                    break
            c['names']+=1
            for key,p in [('old',old),('new',new)]:
                if p:c[key+('hit' if p[0]==n else 'bad')]+=1

print("RESULT fuzzy",dict(c))
assert not c['false'] and c['newhit']>=c['oldhit']
