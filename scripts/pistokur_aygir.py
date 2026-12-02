"""pistokur.com.tr aygır (baba) mesafe/pist başarı dağılımı: elle, seyrek (2 sn arayla), yalnızca listedeki ilk 20 İngiliz aygır. Çıktı veri/pistokur/aygir_mesafe.csv.
Kullanım: pistokur_aygir.py [İngiliz|Arap] (ağ ister; canlı sistemde çalışmaz)."""
import re,html,urllib.parse,urllib.request,time,csv,os
K=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
U='https://pistokur.com.tr/pedigri'
def get(q):
    r=urllib.request.Request(U+'?'+urllib.parse.urlencode(q),headers={'User-Agent':'at-yarisi-arastirma'})
    return urllib.request.urlopen(r,timeout=30).read().decode('utf-8')
def metin(t):
    t=re.sub(r'<(script|style)[\s\S]*?</\1>','',t); t=re.sub(r'<[^>]+>','\n',t); t=html.unescape(t)
    return [x.strip() for x in t.split('\n') if x.strip()]
import sys
IRK=sys.argv[1] if len(sys.argv)>1 else 'İngiliz'
liste=get({'breed':IRK,'sire':'','q':''})
S=re.findall(r'sire=([^"&]+)[^>]*>[\s\S]{0,300}?\((\d[\d.,]*) Tay\)',liste)
satir=[]
for a,n in S:
    ad=urllib.parse.unquote(a); time.sleep(2)
    L=metin(get({'breed':IRK,'sire':ad,'q':''}))
    def blok(bas,son):
        i=L.index(bas); j=L.index(son,i) if son in L[i:] else i+16
        return L[i+1:j]
    d={}
    for anahtar in ('1000-1400 m','1400-1800 m','1800-2200 m','2200+ m','Kum','Çim','Sentetik'):
        if anahtar in L:
            i=L.index(anahtar); d[anahtar]=(L[i+1],L[i+2])
    satir.append([ad,n,L[L.index('GENEL WR')+1] if 'GENEL WR' in L else '']+[x for k in ('1000-1400 m','1400-1800 m','1800-2200 m','2200+ m','Kum','Çim','Sentetik') for x in d.get(k,('',''))])
with open(os.path.join(K,'veri','pistokur','aygir_mesafe.csv' if IRK=='İngiliz' else 'aygir_mesafe_arap.csv'),'w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['aygir','tay','genel_wr']+[f'{k}_{s}' for k in ('m1000_1400','m1400_1800','m1800_2200','m2200p','kum','cim','sentetik') for s in ('say','oran')]); w.writerows(satir)
print(len(satir))
