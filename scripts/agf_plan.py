"""Koşu günü kayıt planı (kullanıcı kuralı, 19.11). agf_dongu.sh her dakika çağırır; zamanı gelen işi bir kez yapar.
  1) 08:00–ilk koşu: iki kaynakta TAM AGF alınana kadar 5 dakikada bir agf_kayit (+ AGF gelince analiz/dondurma)
  2) 12:00: bir kontrol kaydı
  3) her koşudan 1 saat önce: bir kayıt + TJK/ebayi AGF karşılaştırması (agf_karsilastir.py → GUNLUK.md)
  4) her koşudan sonra (başlangıç + 15 dk): sonuç kontrolü (canli_takip → veri/canli_takip*.csv)
Durum: veri/plan/<tarih>.json. Koşu saatleri: ebayi program kosular/<HIP>.json. Çıkış kodu 3 = günün bütün işleri bitti."""
import sys,os,json,subprocess,datetime
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import agf_tam   # -I ile script dizini sys.path'te olmaz
K=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TZ=datetime.timezone(datetime.timedelta(hours=3)); simdi=datetime.datetime.fromisoformat(os.environ['PLAN_SIMDI']).replace(tzinfo=TZ) if os.environ.get('PLAN_SIMDI') else datetime.datetime.now(TZ); g=simdi.date()
DENEME=bool(os.environ.get('PLAN_DENEME'))   # deneme: işleri çalıştırmaz, yalnızca yazar
EBK={'IZMIR':'İzmir','ISTANBUL':'İstanbul','SANLIURFA':'Şanlıurfa','ELAZIG':'Elazığ','DIYARBAKIR':'Diyarbakır','ADANA':'Adana','BURSA':'Bursa','ANKARA':'Ankara','KOCAELI':'Kocaeli','ANTALYA':'Antalya'}
tmp=os.path.join(K,'veri','plan'); os.makedirs(tmp,exist_ok=True); PF=os.path.join(tmp,f'{g.isoformat()}.json')   # git'te: GitHub Actions çalıştırmaları arasında korunur
P=json.load(open(PF)) if os.path.exists(PF) else {}
def kaydet():
    with open(PF+'.tmp','w',encoding='utf-8') as f:
        json.dump(P,f,ensure_ascii=False,indent=0)
    os.replace(PF+'.tmp',PF)
def eb(p):
    try: return json.loads(subprocess.run(['curl','-sS','-f','--max-time','60','-A','Mozilla/5.0','https://ebayi.org/s/d/'+p],capture_output=True).stdout.decode('utf-8'))
    except Exception: return None
ALINDI=[False]
kayit_ok=False
def calis(*a):
    global kayit_ok
    if a[0]=='agf_kayit.py' and ALINDI[0]:
        return kayit_ok
    if DENEME:
        print('   [deneme] çalışırdı:',*a)
        return True
    if a[0]=='tahmin_10dk.py' and len(a)==4:
        path=os.path.join(K,'veri','tahminler_10dk',a[1]+'.json')
        if os.path.isfile(path):
            with open(path,encoding='utf-8') as f:
                if f'{a[2]}|{a[3]}' in json.load(f)['kosular']:
                    return True
    try:
        proc=subprocess.run([sys.executable,'-I',os.path.join(K,'scripts',a[0]),*a[1:]],
                            timeout=150 if a[0]=='agf_kayit.py' else 600)
        ok=proc.returncode==0
        if ok and a[:2]==('ogrenme.py','canli'):
            path=os.path.join(K,'veri','ogrenme','canli',a[2]+'.json')
            ok=os.path.isfile(path)
            if ok:
                with open(path,encoding='utf-8') as f:
                    ok=a[3] in json.load(f)
    except (OSError,subprocess.TimeoutExpired,ValueError):
        ok=False
    if a[0]=='agf_kayit.py':
        ALINDI[0]=True
        kayit_ok=ok
    if not ok:
        print(f"::warning::{a[0]} tamamlanamadı ({simdi:%H:%M})",flush=True)
    return ok
if simdi.hour<8: sys.exit(0)
# Boş veya eksik programı gün boyu kalıcı hale getirme.
if not P.get('kosular') or P.get('eksik_program') or not all(P['kosular'].values()):
    Y=eb(f"program/{g:%Y%m%d}/yarislar.json")
    program={h:r for h,r in P.get('kosular',{}).items() if r}
    eksik=not Y
    for y in Y or []:
        if y.get('KEY') not in EBK: continue
        L=eb(f"program/{g:%Y%m%d}/kosular/{y['KEY']}.json") or []
        saatler={str(k['NO']):k['SAAT'] for k in L if k.get('SAAT')}
        if saatler: program[EBK[y['KEY']]]=saatler
        else: eksik=True
    if not program:
        print('Program henüz eksik, sonraki turda yeniden denenecek')
        sys.exit(0)
    P['eksik_program']=eksik
    P['kosular']=program
    P.setdefault('yapilan',[]); kaydet()
KS=P['kosular']
ilk_kosu=min(int(t[:2])*60+int(t[3:]) for R in KS.values() for t in R.values())
yap=set(P['yapilan']); hm=simdi.strftime('%H:%M'); dk=lambda t:int(t[:2])*60+int(t[3:])
def is_(anahtar,fn):
    if anahtar in yap: return True
    errors=P.setdefault('hatalar',{})
    n=errors.get(anahtar,{}).get('deneme',0)
    if n>=3: return False
    print(f"{hm} {anahtar}",flush=True)
    result=fn()
    if result is False or (isinstance(result,tuple) and False in result):
        errors[anahtar]={'deneme':n+1,'saat':hm}
        if n==2: print(f"::error::{anahtar} üç denemede tamamlanamadı")
        kaydet()
        return False
    errors.pop(anahtar,None)
    yap.add(anahtar)
    P['yapilan']=sorted(yap)
    kaydet()
    return True
# 1) sabah ilk AGF
kd=os.path.join(K,'veri','agf_kayit',g.isoformat())
ilk_tamam=all(os.path.exists(os.path.join(kd,f"ILK_{h}.csv")) for h in KS)
ilk_iki=ilk_tamam and all(os.path.exists(os.path.join(kd,f"ILK_{h}_ebayi.json")) for h in KS)   # iki kaynakta da ilk AGF alındı mı
tam_iki=ilk_tamam and all(os.path.exists(os.path.join(kd,f"TAM_{h}.csv")) and os.path.exists(os.path.join(kd,f"TAM_{h}_ebayi.json")) for h in KS)   # iki kaynakta da TAM (dolu) AGF alındı mı
if dk(hm)<ilk_kosu and not tam_iki and dk(hm)-P.get('son_sabah',-99)>=5:
    print(f"{hm} sabah AGF kontrolü",flush=True); P['son_sabah']=dk(hm); kaydet(); calis('agf_kayit.py'); ALINDI[0]=False; calis('agf_sonrasi_analiz.py'); calis('agf_karsilastir.py',g.isoformat())
# ilk AGF alındıktan sonra öğleye kadar 15 dk'da bir görüntü: TJK ile ebayi AGF'si ne zaman aynılaşıyor, sabah AGF nasıl oturuyor
if tam_iki and '08:00'<=hm<'12:00' and dk(hm)-P.get('son_sabah2',-99)>=15:
    P['son_sabah2']=dk(hm); kaydet(); calis('agf_kayit.py')
# ilk AGF'si kaydedilmiş ama tahmini dondurulmamış hipodrom varsa analiz 5 dakikada bir yeniden denenir
# dondurma TAM (altılıdaki her koşuda AGF dolu) görüntüyle yapılır; ilk yayın kısmi gelir (22 dk kadar). Yedek: TAM 10:15'e kadar oluşmazsa ILK ile dondur.
def agf_hazir(h): return (os.path.exists(os.path.join(kd,f"TAM_{h}.csv")) and agf_tam.olgun(kd,h,simdi.astimezone(datetime.timezone.utc))) or (os.path.exists(os.path.join(kd,f"ILK_{h}.csv")) and hm>='10:15')   # TAM'dan 15 dk sonra dondur
bekleyen=[h for h in KS if agf_hazir(h) and not os.path.exists(os.path.join(K,'veri','tahminler',f"{g.isoformat()}_{h}.json"))]
if bekleyen and dk(hm)-P.get('son_analiz',-99)>=5:
    print(f"{hm} dondurulmamış: {', '.join(bekleyen)} → analiz",flush=True); P['son_analiz']=dk(hm); kaydet(); ALINDI[0]=False; calis('agf_sonrasi_analiz.py')
# 2) 12:00 kontrol
# Koşular erken başlarsa öğle kontrolü öne çekilir: min(12:00, ilk koşu − 90 dk); sabah ilk AGF alınmadan yapılmaz.
ogle=min(12*60,ilk_kosu-90)
if dk(hm)>=ogle and (ilk_tamam or hm>'10:30'): is_('12:00 kontrol',lambda:(calis('agf_kayit.py'),ALINDI.__setitem__(0,False),calis('agf_sonrasi_analiz.py')))
# 2b) hipodrom sicili (koşacak atların bu hipodromdaki geçmişi), v9 dondurmadan sonra günde bir kez (kullanıcı onayı 27.11)
if dk(hm)>=ogle and all(os.path.exists(os.path.join(K,'veri','tahminler',f"{g.isoformat()}_{h}.json")) for h in KS): is_('hipodrom sicili',lambda:(calis('mesafe_tipi.py',g.isoformat()),calis('hipodrom_sicil.py',g.isoformat()),calis('jokey_ae.py',g.isoformat()),calis('kosu_riski_gecmis.py',g.isoformat()),calis('kosu_riski_v2.py',g.isoformat())))
# Önce tüm hipodromlar için tek görüntü al, sonra yakın startları işle.
ara = sorted((dk(t)-dk(hm),h,no) for h,R in KS.items() for no,t in R.items()
             if 0 < dk(t)-dk(hm) <= 60)
if ara and not DENEME and (not ALINDI[0] and (min(x[0] for x in ara)<=5 or any(m==left for left,_,_ in ara for m in (60,30,10)))):
    calis('agf_kayit.py')
if not DENEME:
    for left,h,no in ara:
        for m in (1,5,10,30,60):
            if 0<=m-left<min(5,m):
                is_(f'{h} {no}. koşu ara model {m}',lambda:calis('tahmin_10dk.py',g.isoformat(),h,no,str(m)))
# 3) koşudan 1 saat önce  4) koşudan sonra
for h,R in KS.items():
    for no,t in R.items():
        # -60 dk: kayıt + TJK/ebayi AGF karşılaştırması (veri/agf_kayit/<tarih>/karsilastirma.json, GUNLUK.md)
        if dk(t)-60<=dk(hm)<dk(t): is_(f"{h} {no}. koşu -60dk kayıt",lambda h=h,no=no:calis('agf_kayit.py') and calis('agf_karsilastir.py',g.isoformat(),h,no))
        # para girişi için koşuya yakın görüntüler (−120 ile −1 dk arası); aynı dakikada birden çok iş tek kayıtla yapılır (ALINDI)
        for e in (120,90,45,30,20,15,12,10,5,3,1):
            if dk(t)-e<=dk(hm)<dk(t): is_(f"{h} {no}. koşu -{e}dk kayıt",lambda:calis('agf_kayit.py'))
        # son dakika piyasa özeti + −10 dk tahmini (tetik −12 dk: tur gecikirse de gerçekte ≈−10 dk'da çıkar; −12 dk görüntüsünden sonra): veri/son_dakika/<tarih>/<hip>_<koşu>.md (yalnızca bilgi)
        if dk(t)-12<=dk(hm)<dk(t) and (not ALINDI[0] or kayit_ok): is_(f"{h} {no}. koşu son dakika özeti",lambda h=h,no=no:(calis('tahmin_10dk.py',g.isoformat(),h,no),calis('son_dakika_ozet.py',g.isoformat(),h,no)))
        if dk(t)-5<=dk(hm)<dk(t) and (not ALINDI[0] or kayit_ok):
            is_(f"{h} {no}. koşu öğrenme",lambda h=h,no=no:calis('ogrenme.py','canli',g.isoformat(),f'{h}|{no}'))
        for e in (20,45):   # kazanan profili (sürpriz analizi); para takibinden sonra
            if dk(hm)>=dk(t)+e: is_(f"{h} {no}. koşu kazanan profili +{e}",lambda h=h,no=no:calis('kazanan_profil.py',g.isoformat(),h,no))
        for e in (15,40):   # sonuç geç gelirse ikinci deneme
            if dk(hm)>=dk(t)+e: is_(f"{h} {no}. koşu para takibi +{e}",lambda h=h,no=no:(calis('para_takip.py',g.isoformat(),h,no),calis('ogrenme.py','rapor',g.isoformat())))
        if dk(hm)>=dk(t)+15 and os.path.exists(os.path.join(K,'veri','tahminler',f"{g.isoformat()}_{h}.json")):
            is_(f"{h} {no}. koşu sonrası kontrol",lambda h=h:calis('canli_takip.py',g.strftime('%d.%m.%Y'),h))
son=max(dk(t) for R in KS.values() for t in R.values())
if not P.get('eksik_program') and dk(hm)>=son+15 and all(f"{h} {no}. koşu sonrası kontrol" in yap for h,R in KS.items() for no in R):
    if is_('doğruluk raporu',lambda:(calis('agf_dogruluk.py'),calis('guven_araligi.py'),calis('surpriz_ayri.py'),calis('hata_raporu.py'),calis('puan_10dk.py',g.isoformat()),calis('kosu_tipi_kayit.py'),calis('kosu_tipi_rapor.py'),calis('soy_tercih.py'),calis('gozden_kacan_ozellik.py'))): sys.exit(3)
if not P.get('eksik_program') and dk(hm)>=son+120:
    is_('doğruluk raporu',lambda:(calis('agf_dogruluk.py'),calis('guven_araligi.py'),calis('surpriz_ayri.py'),calis('hata_raporu.py'),calis('puan_10dk.py',g.isoformat()),calis('kosu_tipi_kayit.py'),calis('kosu_tipi_rapor.py'),calis('soy_tercih.py'),calis('gozden_kacan_ozellik.py')))
    sys.exit(3)
