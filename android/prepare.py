"""Derleme için son yedi günü kompakt bir çevrimdışı pakete dönüştür."""
from pathlib import Path
import json, sys, datetime, csv, gzip

root=Path(__file__).resolve().parent
v=root.parent/"veri"
def read(path):
    return json.loads(path.read_text()) if path.exists() else {}

days={}
for f in sorted((v/"tahminler_10dk").glob("????-??-??.json"))[-7:]:
    day=f.stem
    cards=read(f)["kosular"]
    history=read(v/"hipodrom_sicil"/f"{day}_analiz.json")
    distances=read(v/"hipodrom_sicil"/f"{day}_mesafe.json")
    morning={}
    plan=read(v/"plan"/f.name)["kosular"]
    for hip in plan:
        morning[hip]=read(v/"tahminler"/f"{day}_{hip}.json")
    for key,r in cards.items():
        info=history.get(r["hip"],{}).get(str(r["kosu"]),{})
        r["grup"]=info.get("grup",{})
        for a in r["atlar"]:
            a.pop("tercih",None)
            h=info.get("atlar",{}).get(a["ad"],{})
            a["sicil"]=h
            a["distance"]=distances.get(r["hip"],{}).get(a["ad"],{})
            for k in ("jokey","kilo","hp"):
                a[k]=h.get(k)
        r["am"]=read(v/"agf_kayit"/day/("TAM_"+r["hip"]+"_ebayi.json")).get(str(r["kosu"]))
        r["series"]=[]
        clock=int(r["saat"][:2])*60+int(r["saat"][3:])
        first=min(plan[r["hip"]].values())
        opening=int(first[:2])*60+int(first[3:])-60
        for snap in sorted((v/"agf_kayit"/day).glob(r["hip"]+"_????UTC_ebayi.json")):
            hm=snap.name.split("_")[1][:4]
            t=(int(hm[:2])+3)*60+int(hm[2:])
            if opening<=t<clock:
                arr=read(snap).get(str(r["kosu"]),{})
                if arr:
                    r["series"].append([f"{t//60:02}:{t%60:02}",arr])
    days[day]=dict(plan=read(v/"plan"/f.name)["kosular"],cards=cards,morning=morning,
                   times=read(v/"agf_kayit"/day/"ilk_zaman.json"),finish=read(v/"denetim/sonuc"/f.name))
for path in sys.argv[1:]:
    raw=read(Path(path))
    hip=raw["hava"]["HIPODROMYERI"]
    starts=[int(k["NO"]) for k in raw["kosular"] if "6'LI GANYAN" in k.get("BAHISLER_TR","")]
    for k in raw["kosular"]:
        d=datetime.datetime.strptime(k["TARIH"],"%d/%m/%Y").date().isoformat()
        if d in days and not days[d].get("program"):continue
        day=days.setdefault(d,dict(plan={},cards={},morning={},times={},finish={},program=True))
        forecast=read(v/"tahminler"/f"{d}_{hip}.json") or read(Path(path).with_name(f"{d}_{hip}.json"))
        if forecast:day["morning"][hip]=forecast
        day["plan"].setdefault(hip,{})[str(k["NO"])]=k["SAAT"]
        horses=[dict(ad=a["AD"],no=a["NO"],jokey=a.get("JOKEYADI"),kilo=a.get("KILO"),hp=a.get("HANDIKAP")) for a in k["atlar"] if not a.get("KOSMAZ")]
        distances=read(v/"hipodrom_sicil"/f"{d}_mesafe.json") or read(Path(path).with_name(f"{d}_mesafe.json"))
        fields="KOD YAS START BABA ANNE ANNEBABA ANTRENORADI KGS TAKI SON6 AGF1 AGF2 AGFSIRA1 AGFSIRA2".split()
        for horse,a in zip(horses,[a for a in k["atlar"] if not a.get("KOSMAZ")]):
            horse["distance"]=distances.get(hip,{}).get(horse["ad"],{})
            horse["raw"]={key:a.get(key) for key in fields}
        day["cards"][f"{hip}|{k['NO']}"]=dict(saat=k["SAAT"],hip=hip,kosu=k["NO"],atlar=horses,scope=[i+1 for i,n in enumerate(starts) if n<=int(k["NO"])<n+6] if starts else None,source="Paket kaydı",tip=dict(irk=k["GRUP_TR"].split()[-1].replace("ler","").replace("lar",""),tur=k["CINSDETAY_TR"],mesafe=k["MESAFE"],pist=k["PISTADI_TR"]))
        card=day["cards"][f"{hip}|{k['NO']}"]
        card["conditions"]={key:k.get(key) for key in "GRUP_TR BILGI_TR ENIYIDERECE ikramiyeler DOVIZ".split()}
        card["weather"]=raw.get("hava",{})
(root/"web"/"archive.json").write_text(json.dumps(days,ensure_ascii=False,separators=(',',':')))

profiles={"segment":{k:[r["kosu"],r["favori_kazanma"]] for k,r in read(v/"irk_zemin_mesafe_profil.json")["segment"].items()}}
for parent in ("baba","anne","annebaba"):
    with (v/"mesafe_profil"/(parent+"_tipi.csv")).open() as f:
        profiles[parent]={r["anne_babasi" if parent=="annebaba" else parent]:r["tip"] for r in csv.DictReader(f)}
with gzip.open(v/"mesafe_profil/at_tipi.csv.gz","rt") as f:
    profiles["at"]={r["kod"]:[r["son_start"],r["tip"],*[int(r[b+"_"+m]) for b in ("kisa","orta","uzun") for m in ("start","gal","ilk3")]] for r in csv.DictReader(f)}
profiles["races"]={k:[r["kosu"],r["favori"],r["s10"]] for k,r in read(v/"kosu_turu_analiz.json").items()}
(root/"web/profiles.json").write_text(json.dumps(profiles,ensure_ascii=False,separators=(',',':')))
