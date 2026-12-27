"""Koşu sonrası gözlemler. Karşılaştırmalar yalnız geçmiş startlara dayanır."""
from collections import defaultdict
from pathlib import Path
from statistics import mean,median
import json,csv

def number(v):
    try:return float(str(v).replace(',','.'))
    except ValueError:return None

def movement(a):
    t=sorted((int(k),v) for k,v in a.get('saniye_sira',{}).items())
    if len(t)<15 or a.get('stil')=='Yetersiz':return {}
    # Ayrık görüntü kesitleri arasında geçiş uydurma.
    smooth={i:median([p for j,p in t if abs(i-j)<=1]) for i,v in t}
    changes=[(i,p,smooth[i-1]) for i,p in smooth.items() if i-1 in smooth and p!=smooth[i-1]]
    repass=any(old==1 and p>1 and any(smooth.get(j)==1 for j in range(i+1,i+11) if all(k in smooth for k in range(i,j+1))) for i,p,old in changes)
    return dict(lider_sn=sum(p==1 for i,p in t),geri_aldi=int(repass),
                atak_sn=next((i for i,p in smooth.items() if i-5 in smooth and all(j in smooth for j in range(i-5,i)) and smooth[i-5]-p>=2),None),
                kazanilan=sum(max(0,old-p) for _,p,old in changes),kaybedilen=sum(max(0,p-old) for _,p,old in changes))

def rate(rows):
    return round(mean(x['kazandi'] for x in rows),4) if rows else None

def build(records,out):
    histories=defaultdict(list)
    trainers=defaultdict(list)
    meeting=defaultdict(list)
    sire=defaultdict(list)
    count=0
    with (out/'profil.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=None
        for key,r in records:
            day,city,n=key.split('_')
            from video_sonuc import winner
            official=winner(key,r,out.parent)
            if official and not any(str(a.get('SONUC'))=='1' for a in r['atlar']):
                for a in r['atlar']:
                    if str(a.get('KOD'))==official['kod'] and str(a.get('NO'))==official['no']:
                        a['SONUC']='1'
            surface=r['pist']
            m=int(r['mesafe'])
            A=[a for a in r['atlar'] if a.get('KOD')]
            if not A:continue
            prev=[histories[str(a['KOD'])][-12:] for a in A]
            def front(z):
                obs=[b['erken'] for b in z if b['erken'] is not None]
                return len(obs)>=2 and sum(x==1 for x in obs)*2>=len(obs)
            pace=sum(map(front,prev))
            quality=[rate(z) for z in prev]
            prior=meeting[day,city,surface]
            updates=[]
            for i,(a,z) in enumerate(zip(A,prev)):
                if not str(a.get('SONUC')).isdigit():continue
                last=z[-1] if z else {}
                rider=a.get('JOKEYADI')
                gate=number(a.get('START'))
                odds=number(a.get('AGF1'))
                trainer=a.get('ANTRENORADI')
                father=a.get('BABAKODU')
                kg=number(a.get('KILO'))
                rivals=[v for j,v in enumerate(quality) if j!=i and v!=None]
                gain=a.get('sira_kazanci')
                pos=int(a['SONUC'])
                eq=a.get('EKURI')
                obs=movement(a)
                x=dict(kosu=key,kod=a['KOD'],at=a['AD'],pist=surface,mesafe=m,grup=r.get('grup'),
                    jokey=rider,antrenor=trainer,start=gate,gec_cikis_boy=a.get('GECCIKIS_BOY'),
                    sonuc=pos,kazandi=int(pos==1),stil=a.get('stil'),erken=a.get('erken'),son=a.get('son'),
                    lider_sn=obs.get('lider_sn'),yeniden_lider=obs.get('geri_aldi'),ilk_atak_video_sn=obs.get('atak_sn'),
                    sira_artis=obs.get('kazanilan'),sira_kayip=obs.get('kaybedilen'),son_kazanc=gain,
                    son_atak_kazanamadi=int(gain>=3 and pos>1) if gain!=None else None,
                    onceki_basarisayisi=sum(b['kazandi'] for b in z),gecmis=len(z),
                    ayni_pist=rate([b for b in z if b['pist']==surface]),
                    yakin_mesafe=rate([b for b in z if abs(b['mesafe']-m)<=200]),
                    ayni_hipodrom=rate([b for b in z if b['kosu'].split('_')[1]==city]),
                    mesafe_farki=m-last['mesafe'] if z else None,
                    jokey_degisti=int(last['jokey']!=rider) if z and rider and last['jokey'] else None,
                    jokey_uyumu=rate([b for b in z if rider and b['jokey']==rider]),
                    kilo=kg,kilo_farki=round(kg-last['kilo'],2) if kg and last.get('kilo') else None,
                    taki=a.get('TAKI'),taki_degisti=int(a['TAKI']!=last['taki']) if z and a.get('TAKI') is not None and last['taki'] is not None else None,
                    dinlenme=a.get('KGS'),ekuri=a.get('EKURI'),ekuri_es=int(any(b!=a and b.get('EKURI')==eq for b in A)) if eq and str(eq)!='0' else None,
                    rakip_ortalama=round(mean(rivals),4) if rivals else None,
                    onceki_uc_sira_iyilesme=z[-3]['sonuc']-z[-1]['sonuc'] if len(z)>=3 else None,
                    antrenor_son100=rate(trainers[trainer][-100:]) if trainer else None,
                    baba_mesafe=rate(sire[father,m//200]) if father else None,
                    agf=odds,agf_fark=round(int(pos==1)-odds/100,4) if odds is not None else None,
                    erken_lider_adayi=int(front(z)) if len([b for b in z if b['erken']!=None])>=2 else None,
                    tempo_lider_adet=pace,tempo_verili_at=sum(sum(b['erken']!=None for b in zz)>=2 for zz in prev),
                    onceki_kosu_ic_start_kazanc=rate([b for b in prior if b['start'] and b['start']<=3]),
                    onceki_kosu_diger_start_kazanc=rate([b for b in prior if b['start'] and b['start']>3]))
                if not writer:
                    writer=csv.DictWriter(f,fieldnames=x.keys(),delimiter=';')
                    writer.writeheader()
                writer.writerow(x)
                updates.append((x,father))
                count+=1
            for x,father in updates:
                histories[str(x['kod'])].append(x)
                trainers[x['antrenor']].append(x)
                prior.append(x)
                sire[father,m//200].append(x)
    print('Profil',len(histories),count)
    return histories

if __name__=='__main__':
    out=Path('veri/video_analiz')
    files=sorted(out.glob('20*_*.json'),key=lambda p:(p.stem.rsplit('_',1)[0],int(p.stem.split('_')[-1])))
    if files:build(((p.stem,json.loads(p.read_text())) for p in files),out)
