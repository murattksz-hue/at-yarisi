"""Hava takibi (3.12, kullanıcı talimatı): biten her koşu için hipodromun hava/pist durumunu ve kazananı kaydeder.
Kullanım: hava_kayit.py <GG.AA.YYYY> <hipodrom>        (canli_takip.py her koşu sonrası kontrolde çağırır)
Kaynak: ebayi.org sonuç JSON'u ('hava' bölümü: hava durumu, sıcaklık, nem, kum/çim pist durumu + ağırlığı). Hava bilgisi o anki okumadır (koşu başına gün içi güncel okuma).
Çıktı: veri/agf_kayit/hava_takip.csv (bir koşu bir kez; üzerine yazılmaz). supriz = G (ganyan>=10) ve/veya A10 (kapanış AGF<%10) kazanan.
Yalnızca okur ve bu dosyaya ekler; hata verirse sessizce çıkar (canlı akışı bozmaz)."""
import os,sys,json,csv,subprocess,datetime
K=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EB={'İzmir':'IZMIR','İstanbul':'ISTANBUL','Şanlıurfa':'SANLIURFA','Elazığ':'ELAZIG','Diyarbakır':'DIYARBAKIR','Adana':'ADANA','Bursa':'BURSA','Ankara':'ANKARA','Kocaeli':'KOCAELI','Antalya':'ANTALYA'}
ALAN=['tarih','hip','kosu','saat','mesafe','pist','cekim_utc','hava','sicaklik','nem','kum','cim','kum_agirlik','cim_agirlik','kazanan','ganyan','agf_kapanis','supriz','kaynak']
def f(v):
    try: return float(str(v).replace(',','.'))
    except Exception: return None
def satirlar(J,gun,hip,kaynak,cekim):
    h=J.get('hava') or {}; out=[]
    for k in J.get('kosular',[]):
        W=[a for a in k.get('atlar',[]) if str(a.get('SONUC'))=='1']
        if not W: continue
        w=W[0]; g=f(w.get('GANYAN')); a=f(w.get('AGF1'))
        sp='+'.join(x for x,c in (('G',g is not None and g>=10),('A10',a is not None and a<10)) if c)
        out.append(dict(tarih=gun,hip=hip,kosu=k.get('NO'),saat=k.get('SAAT'),mesafe=k.get('MESAFE'),pist=k.get('PISTADI_TR'),cekim_utc=cekim,
            hava=h.get('HAVA_TR'),sicaklik=h.get('SICAKLIK'),nem=h.get('NEM'),kum=h.get('KUM_TR'),cim=h.get('CIM_TR'),
            kum_agirlik=h.get('KUMPISTAGIRLIGI'),cim_agirlik=h.get('CIMPISTAGIRLIGI'),kazanan=w.get('AD'),ganyan=w.get('GANYAN'),agf_kapanis=w.get('AGF1'),supriz=sp,kaynak=kaynak))
    return out
def yaz(rows):
    yol=os.path.join(K,'veri','agf_kayit','hava_takip.csv'); eski=set(); ilk=not os.path.exists(yol)
    if not ilk: eski={(r['tarih'],r['hip'],r['kosu']) for r in csv.DictReader(open(yol,encoding='utf-8'))}
    yeni=[r for r in rows if (r['tarih'],r['hip'],str(r['kosu'])) not in eski]
    if yeni:
        with open(yol,'a',encoding='utf-8',newline='') as fh:
            w=csv.DictWriter(fh,fieldnames=ALAN)
            if ilk: w.writeheader()
            w.writerows(yeni)
    return len(yeni)
if __name__=='__main__':
    try:
        g=datetime.datetime.strptime(sys.argv[1],'%d.%m.%Y').date(); hip=sys.argv[2]
        r=subprocess.run(['curl','-sS','--max-time','60','-A','Mozilla/5.0',f"https://ebayi.org/s/d/sonuclar/{g:%Y%m%d}/full/{EB.get(hip,hip.upper())}.json"],capture_output=True).stdout
        J=json.loads(r.decode('utf-8'))
        n=yaz(satirlar(J,g.isoformat(),hip,'canli',datetime.datetime.now(datetime.timezone.utc).strftime('%H:%M')))
        print(f'hava_kayit: {hip} {g} {n} yeni koşu')
    except Exception as e:
        print(f'hava_kayit atlandı: {type(e).__name__}')
