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
