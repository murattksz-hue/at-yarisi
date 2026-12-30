from video_ses22 import report
key='20260101_ADANA_1'
event=dict(no=1,at_adayi='A',olay='lider',anons_baslangic=1.2,anons_bitis=2.2,guven='iki çözüm ve tam ad eşleşti')
sound=dict(kosu=key,olaylar=[event,dict(event,olay='trafik')])
video=dict(atlar=[dict(NO=1,AD='A',KOD='12',saniye_sira={'1':1,'2':1})])
def test(v,s):return report(key,v,s,{})
r=test(video,sound)
assert len(r['gruplar'])==22 and not r['tam_analiz']
assert r['gruplar']['3']['ses_olaylari']==[1] and r['gruplar']['6']['ses_olaylari']==[2]
assert r['ozet']=={'sıra uyumlu':1,'sıra ile doğrulanamaz':1}
assert test({},sound)['ozet']=={'görüntü bekleniyor':2}
assert test(video,{})['gruplar']['1']['ses_durumu']=='ses bekleniyor'
horse=video['atlar'][0]
horse['saniye_sira']={'2':2}
assert test(video,sound)['ozet']['olası çelişki']==1
horse['saniye_sira']={}
assert test(video,sound)['ozet']['sıra eksik, ses adayı']==2
horse['AD']='B'
assert test(video,sound)['ozet']['at adı uyuşmuyor']==2
print('22 grup, sıra, eksik veri, kimlik ve çelişki kontrolleri geçti')

from video_olcum22 import effort,cadence,score
import math
field=[dict(AD=a,NO=i+1,SONUC=i+1,saniye_sira={str(t):i+1 for t in range(40)}) for i,a in enumerate('ABC')]
assert effort(field)['at_no']['1']['toplam_kazanc']==0
assert not effort(field[:2])
pred=dict(olusturma_tr='2026-01-01T11:50:00+03:00',saat='12:00',secim_1='B',secim_ilk3=['B','A','C'],
          atlar=[dict(ad=a,p_birlesik10=p) for a,p in zip('ABC',[.3,.6,.1])])
assert score(pred,'2026-01-01',field)['brier']==.86
assert not score(dict(pred,saat='11:50'),'2026-01-01',field)
assert not score(pred,'2026-01-01',field[:-1])
motion=dict(izler={'1':[[i/4,0,0,80,70,.9] for i in range(12)]},
            ritim_aday_hz=[[1,0,2,[.5+.1*math.sin(i*math.pi/3) for i in range(36)]]],
            adaylar=dict(ritim_aday=[[1,0,2]]))
assert cadence(motion)['adaylar'][0]['ritim_hz']==2
assert not cadence(dict(motion,adaylar={}))
assert not cadence(dict(motion,ortusme=[[1,1,2,.8]]))
assert not cadence(dict(motion,izler={}))
