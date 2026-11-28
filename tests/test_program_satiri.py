"""Adlı koşu (ör. 'TULGA YÜZATLI KOŞUSU') program satırı: koşu saati adın arkasında geldiğinde de okunmalı (28.11 İstanbul 6 verisi boş kalmıştı)."""
import re,glob,os
K=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ADLI='6. Kosu :  TULGA YÜZATLI KOŞUSU 20.00;KV-9; 3 ve Yukarı İngilizler; 58.00kg; 60.00 kg; 60.00 kg; 1400m; Sentetik;;;;Rekor Derece :1.22.22'
NORMAL='1. Kosu :   17.15;ŞARTLI 5/DHÖW/Dişi; 3 Yaşlı Araplar; 57.00kg; 1400m; Sentetik;;;;Rekor Derece :1.31.22'
def desenler():
    out=[]
    for p in ('hipodrom_sicil.py','kosu_riski_modeli.py','kosu_riski_v2.py'):
        s=open(os.path.join(K,'scripts',p),encoding='utf-8').read()
        out+=[d for d in re.findall(r"re\.match\(r'(\(\\d\+\)\\\. Kosu[^']*)'",s) if '{1,2}' in d]
    return out
def test_adli_kosu_saati_okunur():
    D=desenler(); assert len(D)==3
    for d in D:
        a=re.match(d,ADLI); n=re.match(d,NORMAL)
        assert a and a.group(2)=='20.00' and 'KV-9' in a.group(3)
        assert n and n.group(2)=='17.15'
