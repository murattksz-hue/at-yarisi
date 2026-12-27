from video_tempo import History,context,seconds
from video_gorsel import inspect
from types import SimpleNamespace
import numpy as np, cv2 as cv, base64
assert seconds('1.09.03')==69.03 and seconds('0.63.33') is None
r=dict(PISTADI_TR='Sentetik',MESAFE=1200,SON800='0.46.22-0.46.88',pist='Sentetik',mesafe=1200,grup='Arap',atlar=[dict(KOD=3,DERECE='1.18.20',SONUC=1)])
c=context(r,{'KUM_TR':'Normal'})
assert not c['zemin'] and c['son800_sn']==[46.22,46.88]
h=History()
for i in range(1,7):
    row=h.add(f'20260101_X_{i}',r,c)
    assert row['kazanan']['n']==0
assert h.add('20260102_X_1',r,c)['kosu_son800']['n']==6
assert h.add('20260103_Y_1',r,c)['kazanan']['n']==0
def shirt(bgr):
    return base64.b64encode(cv.imencode('.png',np.full((20,20,3),bgr,np.uint8))[1]).decode()
tr=SimpleNamespace(colors={1:[np.eye(12)[0]]*4},lines=[],logs={1:[[i/12,[6 if i<6 else 1,0]] for i in range(18)],2:[]},legs={})
motion=dict(cizgiye_gore_piksel=[],surekli_ortusme=[[.5,.75,1,2,.3]],ritim_aday_hz=[])
r['atlar']=[dict(NO=1,FORMA=shirt([0,0,255])),dict(NO=2,FORMA=shirt([255,0,0]))]
out=inspect(tr,motion,r)
assert out['forma_aday'][0][1]==1 and len(out['yavaslama_aday'])==1
r['atlar'][1]['FORMA']=r['atlar'][0]['FORMA']
assert not inspect(tr,motion,r)['forma_aday']
print('Tempo ve görüntü testleri geçti')
