"""Görüntü ipuçları yalnız inceleme içindir."""
import base64,re,http.client
import numpy as np
import cv2 as cv
from collections import defaultdict

def color(bgr):
    if not bgr.size:return
    h,s,v=cv.split(cv.cvtColor(bgr,cv.COLOR_BGR2HSV))
    hues=h[(s>85)&(v>55)]
    if len(hues)>=max(24,h.size*.12):
        return np.bincount(((hues.astype(int)+7)%180)//15,minlength=12)/len(hues)

def ref(value):
    try:
        match=re.fullmatch(r'https?://medya.tjk.org(/formaftp/\d+\.jpg)',value)
        if match:
            conn=http.client.HTTPSConnection('medya.tjk.org',timeout=3)
            try:
                conn.request('GET',match[1])
                resp=conn.getresponse()
                if resp.status!=200:return
                raw=resp.read(200001)
            finally:conn.close()
        else:raw=base64.b64decode(value.split(',')[-1],validate=True)
        if 0<len(raw)<=200000:
            image=cv.imdecode(np.frombuffer(raw,np.uint8),cv.IMREAD_COLOR)
            if image is not None:return color(image)
    except Exception:return None

def inspect(tr,h,r):
    out=dict(guven='düşük',forma_aday=[],cizgi_aday=[],yavaslama_aday=[],ritim_aday=[],
             sinir='Anonim iz. Renk kimliği, çizgi bariyeri, yavaşlama teması, ritim gerçek adımı doğrulamaz.')
    eligible={j:seq for j,seq in tr.colors.items() if len(seq)>=4}
    if eligible:
        refs=[(a,ref(str(a.get('FORMA') or ''))) for a in r['atlar']]
        out['renk_referansi']=sum(b is not None for a,b in refs)
        if len(refs)>=2 and all(b is not None for a,b in refs):
            for j,seq in eligible.items():
                scores=np.array([[np.minimum(x,b).sum() for a,b in refs] for x in seq])
                avg=scores.mean(axis=0);i,k=avg.argsort()[-2:]
                if avg[k]>.72 and avg[k]-avg[i]>.2 and (scores.argmax(axis=1)==k).mean()>=.8:
                    a=refs[k][0]
                    out['forma_aday'].append([j,a['NO'],a.get('JOKEYADI'),round(float(avg[k]),3),len(seq)])
    prev={}
    slopes={t:(d-y)/(x2-x) for t,x,y,x2,d in tr.lines}
    for t,j,d in h['cizgiye_gore_piksel']:
        if j in prev:
            u,e=prev[j]
            if t-u==.5 and abs(slopes[t]-slopes[u])<.04 and abs(d-e)<20:
                out['cizgi_aday'].append([j,u,t,e,d])
        prev[j]=(t,d)
    for start,end,a,b,_ in h['surekli_ortusme']:
        for j in (a,b):
            def speed(t):
                samples=[abs(z[-1][0]) for z in tr.logs[j] if t<=z[0]<t+.5 and z[-1] is not None]
                if len(samples)>=5:return float(np.median(samples))
            before,after=speed(start-.5),speed(end)
            if before and before>3 and after is not None and after<.55*before:
                out['yavaslama_aday'].append([j,start,end,before,after])
    for j,t,f,_ in h['ritim_aday_hz']:
        seq=[v for u,v in tr.legs[j] if t<=u<t+3]
        if len(seq)!=36 or np.std(seq)<.015:continue
        lag=round(12/f)
        if np.corrcoef(seq[:-lag],seq[lag:])[0,1]>.55:
            out['ritim_aday'].append([j,t,f])
    return out
