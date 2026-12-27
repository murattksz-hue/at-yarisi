from video_ses import events,combine,norm
r={1:dict(AD='Kaplan Ateşi',saniye_sira={'42':1}),6:dict(AD='Georgetown')}
def parse(s,t=40):
    return events([(w,t+i/2,t+(i+1)/2) for i,w in enumerate(norm(s).split())],r)
s='bir numaralı Kaplan Ateşi liderliğini sürdürüyor'
a=parse(s)
assert len(a)==1 and a[0][:2]==(1,'lider')
assert not combine(a,a,r)[0]['goruntu_sirasi_yok']
assert not combine(a,parse(s,50),r)
assert not combine(a,[],r)
assert not parse('altı numaralı Kaplan Ateşi liderliği aldı')
assert not parse('bir numaralı Kaplan Ateşi liderliği almaya çalışıyor')
assert not parse('on bir numaralı Kaplan Ateşi liderliği aldı')
assert parse('6 numaralı George Town atakları var')[0][:2]==(6,'atak')
print('Ses eşleştirme kontrolleri geçti')
