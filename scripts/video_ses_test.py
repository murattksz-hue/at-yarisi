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
