from video_ses import events,combine,norm
r={1:dict(AD='Kaplan Ateşi',saniye_sira={'42':1}),6:dict(AD='Georgetown')}
def parse(s,t=40):
    return events([(w,t+i/2,t+(i+1)/2) for i,w in enumerate(norm(s).split())],r)
s='bir numaralı Kaplan Ateşi liderliğini sürdürüyor'
a=parse(s)
assert len(a)==1 and a[0][:2]==(1,'lider')
assert not combine(a,a,r)[0]['goruntu_sirasi_yok']
assert len(combine(a,parse(s,50),r))==2
assert combine(a,[],r)[0]['guven']=='belirsiz'
assert parse('altı numaralı Kaplan Ateşi liderliği aldı')[0][4]<1
assert not parse('bir numaralı Kaplan Ateşi liderliği almaya çalışıyor')
assert not parse('on bir numaralı Kaplan Ateşi liderliği aldı')
assert parse('6 numaralı George Town atakları var')[0][:2]==(6,'atak')
print('Ses eşleştirme kontrolleri geçti')
r[1]['saniye_sira']={'42':3}
assert combine(a,a,r)[0]['goruntu_karsilastirma']=='olası çelişki'
from unittest.mock import patch
from types import SimpleNamespace
from video_ses import listen
class Model:
    def transcribe(self,audio,**kwargs):
        assert kwargs['no_speech_threshold'] is None and not kwargs['vad_filter']
        return iter([SimpleNamespace(start=0,end=1,text='Bilinmeyen anons',words=[])]),None
with patch('subprocess.check_output',return_value=bytes(64000)) as run:
    d=listen(Model(),'örnek',r)
    assert '-t' not in run.call_args.args[0]
    assert not d['olaylar'] and len(d['anlatim'])==2
    assert all(x[0]['metin']=='Bilinmeyen anons' for x in d['anlatim'].values())
from video_ses import identify, mentions, transcript, annotate
r={3:{'AD':'BACK TO GLORY'},4:{'AD':'CALL ME FREE'},1:{'AD':'NEJDET BAŞKAN'}}
def check(s):
    w=[(x,i*.3,i*.3+.25) for i,x in enumerate(norm(s).split())]
    return combine(events(w,r),[],r)
assert check('3 numaralı Bektu Glori atak yapıyor')[0]['isim_benzerligi']>.9
assert not check('4 numaralı Back to Glory atak yapıyor')
assert not check('3 numaralı tanınmayan at atak yapıyor')
for s,no in [('Bektu Glori',3),('Becto Glorio',3),('Bektiglori',3),('Kolmey Free',4),('Necdet Başkan',1)]:
    assert identify(norm(s).split(),r,no)[0]==no,s
assert identify(['bektu','glori'],r)[0]==3
assert identify(['bektu','glori'],{**r,5:{'AD':'BEKTU GLORY'}},3) is None
assert identify(['call','me','free'],r,3) is None
parts=[dict(metin='Üç numaralı',baslangic=75,bitis=76),dict(metin='Becto Glorio',baslangic=77,bitis=78)]
assert mentions(parts,r)[0]['no']==3
assert not mentions([parts[0],dict(parts[1],baslangic=80,bitis=81)],r)
try:transcript('20260917_ANKARA_7','20260917_ANKARA_8\nSerbest çözüm\n[1.00–2.00 sn] Bektu Glori')
except ValueError:pass
else:raise AssertionError('race mismatch')
assert not identify(['gul'],{1:dict(AD='GÜL'),2:dict(AD='GUL')},1)
assert identify(['bektiglori'],r,3)[0]==3
print('Fonetik, çelişki ve zaman aralığı testleri geçti')
from video_esle import match
key='20260917_ANKARA_7'
video={'atlar':[dict(NO='3',KOD='123',AD='BACK TO GLORY',saniye_sira={'3':1})]}
def flags(sa,sb):
    def run(s):return events([(x,i/2,(i+1)/2) for i,x in enumerate(norm(s+' atak yapıyor').split())],r)
    return match(key,video,dict(kosu=key,olaylar=combine(run(sa),run(sb),r)))[0]
first='3 numaralı Bektu Glori'
second='3 numaralı Becto Glorio'
assert flags(first,second)=={'123':2}
assert flags(first,'3 numaralı Call Me Free')=={}
assert flags(first,'4 numaralı Bektu Glori')=={}
print('Mobil ses işaretleri testi geçti')
old=dict(olaylar=[dict(no=3,at_adayi='BACK TO GLORY',olay='atak',iki_cozumde=True,anons_baslangic=75.4,anons_bitis=78)])
annotate(old,{'serbest':parts,'isim_listeli':parts},r)
assert match(key,video,old)[0]=={'123':2}
old['olaylar'][0]['olay']='lider'
video['atlar'][0]['saniye_sira']={'76':2}
assert not match(key,video,old)[0]

from video_ses import from_archive
assert events([('bir',0,1),('numaralı',1,2),('Kaplan Ateşi',2,3),('liderliğini sürdürüyor',3,4)],{1:{'AD':'Kaplan Ateşi'}})[0][3]==4
for txt in ('[1.00-3.00] üç numaralı Back to Glory atak yapıyor',key+'\nSerbest çözüm\n[1.00–3.00 sn] üç numaralı Back to Glory atak yapıyor'):
    restored=from_archive(key,transcript(key,txt),r,'test')
    assert not restored['tam_analiz'] and restored['olaylar'][0]['no']==3
    assert not restored['olaylar'][0]['iki_cozumde']

from video_ses import queue_priority
def priority(key, archived=False, measured=True):
    return queue_priority(key, '20270101', archived, measured)
assert priority('20260110_IZMIR_1') < priority('20250101_BURSA_1', True)
assert priority('20260110_IZMIR_1') < priority('20270101_IZMIR_1')
assert priority('20260110_IZMIR_1', True) < priority('20260110_IZMIR_1')
assert priority('20260110_IZMIR_1') < priority('20260110_IZMIR_1', False, False)

from video_ses import owns_race
keys=['20251221_ADANA_1','20260315_ADANA_2','20261231_IZMIR_10']
parts=[{k for k in keys if owns_race(k,w)} for w in ('0','1')]
assert parts[0].isdisjoint(parts[1]) and set.union(*parts)==set(keys)
assert all(owns_race(k,None) for k in keys)
try:owns_race(keys[0],'2')
except ValueError:pass
else:raise AssertionError('Geçersiz işçi')
