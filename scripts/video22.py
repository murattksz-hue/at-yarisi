"""Koşu sonrası inceleme. Boş değer ölçülemedi demektir. Onay üretmez."""
from video_kontrol import audit,before
import csv,json,datetime as dt
from pathlib import Path
from itertools import combinations,groupby
from statistics import median
from video_profil import number

fields="""Start:start gec_cikis_boy erken
Karakter:stil erken son
Saniyelik:lider_sn sira_artis sira_kayip
Viraj:
Sprint:son_kazanc ilk_atak_video_sn
Trafik:
Jokey:jokey jokey_degisti jokey_uyumu
Pist ve mesafe:pist grup mesafe ayni_pist yakin_mesafe ayni_hipodrom mesafe_farki baba_mesafe
Form:dinlenme kilo kilo_farki taki_degisti
Sürpriz:son_atak_kazanamadi
Tempo:tempo_lider_adet tempo_verili_at erken_lider_adayi
Rakip:rakip_ortalama
Enerji:
Mücadele:yeniden_lider
Gün etkisi:onceki_kosu_ic_start_kazanc onceki_kosu_diger_start_kazanc
Gelişim:onceki_uc_sira_iyilesme
Zorluk:
Eküri:ekuri ekuri_es
Adım:
Antrenör:antrenor antrenor_son100
AGF:agf agf_fark sonuc
Model hatası:""".splitlines()
limits='kapı zamanı|baskı|metrik hız|viraj ve kulvar|ara dereceler|temas|teşvik|zemin nemi|hazırlık kapsamı|gizli güç|gerçek tempo|sonraki startlar|fiziksel enerji|ikili mücadele|kulvar etkisi|form nedeni|trafik kaybı|taktik|adım boyu|plan|oran zamanı|yeniden eğitim'.split('|')
def norm(s):
    return s.upper().translate(str.maketrans('İŞÜÖÇĞ','ISUOCG'))
def read(p):
    return json.loads(p.read_text()) if p.exists() else {}
def inspect_frames(boxes):
    overlap=[]; single=[]
    for t,bs in boxes.items():
        if len(bs)==1 and bs[0][4]>=.85:single.append(int(t))
        if any(min(a[2],b[2])>max(a[0],b[0]) and min(a[3],b[3])>max(a[1],b[1]) for a,b in combinations(bs,2)):
            overlap.append(int(t))
    return dict(ornek=len(boxes),kutu_ortusme_sn=overlap,tek_kutu_sn=single)
def metrics(row,a,work,model,date):
    g={i:{k:row[k] for k in line.split(':')[1].split() if row.get(k)} for i,line in enumerate(fields,1)}
    trace={int(k):int(v) for k,v in a.get('saniye_sira',{}).items() if v}
    if trace:g[3]['okunan_sn']=len(trace)
    if len(trace)>=15 and row.get('stil')!='Yetersiz':
        moves=[]
        for t in sorted(trace):
            if all(j in trace for j in range(t-5,t+1)) and (not moves or t-moves[-1]>=6):
                if median(trace[j] for j in range(t-5,t-2))-median(trace[j] for j in range(t-2,t+1))>=2:moves.append(t)
        g[13]['ayrik_sira_kazanim_sn']=moves
        if a.get('gec_lider') is not None:g[5]['gec_lider']=a['gec_lider']
    pos=number(row.get('sonuc')); agf=number(row.get('agf')); early=number(row.get('erken'))
    if pos and early:g[17]['erken_bitis_sira_farki']=early-pos
    if pos and agf is not None and agf<10:g[10]['dusuk_agf_ilk3']=pos<=3
    runs=[]
    for w in work.get('idmanlar',[]) or []:
        try:d=dt.datetime.strptime(w['tarih'],'%d.%m.%Y').date()
        except (ValueError,KeyError,TypeError):continue
        if d<date and w.get('tur')=='Galop':runs.append((d,(w.get('split') or {}).get('400')))
    if runs:
        day,split=max(runs,key=lambda x:x[0])
        g[9].update(galop_gun=(date-day).days,galop_400=split)
    p=model.get(row['at'])
    if p is not None and pos:
        g[22].update(p=p,hata_kare=round((int(pos==1)-p)**2,6),sira=1+sum(q>p for q in model.values()))
    return {i:x for i,x in g.items() if x}
def build(out,records,root=Path('veri')):
    from video_tempo import History
    history=History()
    dest=out/'analiz22';dest.mkdir(exist_ok=True)
    with (out/'profil.csv').open(encoding='utf-8-sig') as f:
        rows={(r['kosu'],r['kod']):r for r in csv.DictReader(f,delimiter=';')}
    for day,group in groupby(records,lambda x:x[0][:8]):
        date=dt.datetime.strptime(day,'%Y%m%d').date()
        bets=read(root/'tahminler_10dk'/f'{date}.json').get('kosular',{})
        work={norm(p.stem.split('_',1)[1]):read(p) for p in (root/'galop').glob(f'{date}_*.json')}
        data={}
        for key,r in group:
            _,city,n=key.split('_')
            b=next((v for k,v in bets.items() if norm(k)==city+'|'+n),{})
            model={}
            if before(b,date):
                for h in b.get('atlar',[]):
                    p=number(h.get('p_birlesik10'))
                    if p is not None and 0<=p<=1:model[h.get('ad')]=p
            horses={}
            for a in r['atlar']:
                code=str(a.get('KOD'));row=rows.get((key,code))
                if row:horses[code]=metrics(row,a,work.get(city,{}).get(row['at'],{}),model,date)
            info=inspect_frames(r.get('goruntu_at_kutulari',{}))
            if r.get('iz_surum'):
                h=r['hareket']
                if "adaylar" in h:info["gorsel"]=h["adaylar"]
                info.update(anonim_iz=len(h['izler']),kamera_eslesme=h['kamera_eslesme'],kare=h['kare'],
                            konum_ornek=len(h.get('cizgiye_gore_piksel',[])),surekli_ortusme=h.get('surekli_ortusme',[]),cizgi_aday_sayisi=len(h['cizgi_adaylari']),ortusme_ornekleri=len(h['ortusme']),
                            ritim_aday_hz=[z[:3] for z in h['ritim_aday_hz']],kaynak=key+'.json')
            data[key]=dict(atlar=horses,inceleme=info,kontrol=audit(r,horses))
            c=r.get("resmi") or read(out/"tempo"/f"{day}_{city}.json").get(n,{})
            data[key]["tempo"]=history.add(key,r,c)
        result=dict(tam_analiz=False,aciklama='gecen dizisi 1–22 sırasıyla kısmi kontrolden geçen at sayısıdır. aday anonim görüntü örneklerini sayar. Tam doğrulama için ayrı inceleme gerekir. Eksik numara veri yok. 6 ve 19 için anonim inceleme kareleri temas veya adım kanıtı değildir. 4 için viraj işareti yok.',gruplar={i:[s.split(':')[0],l] for i,(s,l) in enumerate(zip(fields,limits),1)},kosular=data)
        # Geçmişi referans olarak koru, kapsam dışı raporları yeniden yazma.
        from video_drive import in_scope
        if not in_scope(day):continue
        (dest/f'{day}.json').write_text(json.dumps(result,ensure_ascii=False,separators=(',',':')))
if __name__=='__main__':
    out=Path('veri/video_analiz')
    if (out/'profil.csv').exists():build(out,((p.stem,read(p)) for p in sorted(out.glob('20*_*.json'))))
