"""Compact, versioned monthly inputs for the Android predictor."""
from pathlib import Path
import csv,json,hashlib
from itertools import groupby
def encode(x):
    return json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()
def scalar(x):
    if not x:return None
    try:return float(x)
    except ValueError:return x
def build(out):
    root=out/'mobil';root.mkdir(exist_ok=True)
    index={}
    with (out/'profil.csv').open(encoding='utf-8-sig') as f:
        reader=csv.reader(f,delimiter=';')
        header=next(reader)
        assert len(header)==48 and header[:3]==['kosu','kod','at']
        for month,rows in groupby(reader,lambda r:r[0][:6]):
            records=[]
            for day,group in groupby(rows,lambda r:r[0][:8]):
                races=json.loads((out/'analiz22'/f'{day}.json').read_bytes())['kosular']
                for r in group:
                    key,code,name=r[:3]
                    a=races[key]['atlar'].get(code,{})
                    moves=a.get('13',{}).get('ayrik_sira_kazanim_sn')
                    gain=a.get('17',{}).get('erken_bitis_sira_farki')
                    x=[scalar(r[i]) for i in (0,3,4,6,10,12,13,15,16,18,19,20,21,9,30,32,37,42,7,14)]
                    records.append([code,name,x+[None,len(moves) if moves is not None else None,gain]])
            if month in index:raise ValueError(month)
            b=encode(records)
            index[month]=[hashlib.sha256(b).hexdigest(),len(records)]
            (root/f'{month}.json').write_bytes(b)
    from video_esle import publish
    publish(out,root,encode)
    if index:(root/'index.json').write_bytes(encode(index))
if __name__=='__main__':build(Path('veri/video_analiz'))
