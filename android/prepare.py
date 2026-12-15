"""Derleme için son yedi günü kompakt bir çevrimdışı pakete dönüştür."""
from pathlib import Path
import json, sys, datetime

root=Path(__file__).resolve().parent
v=root.parent/"veri"
def read(path):
    return json.loads(path.read_text()) if path.exists() else {}

days={}
for f in sorted((v/"tahminler_10dk").glob("????-??-??.json"))[-7:]:
    day=f.stem
    cards=read(f)["kosular"]
    history=read(v/"hipodrom_sicil"/f"{day}_analiz.json")
    morning={}
    for hip in read(v/"plan"/f.name)["kosular"]:
        morning[hip]=read(v/"tahminler"/f"{day}_{hip}.json")
    for key,r in cards.items():
        info=history.get(r["hip"],{}).get(str(r["kosu"]),{})
        r["grup"]=info.get("grup",{})
        for a in r["atlar"]:
            a.pop("tercih",None)
            h=info.get("atlar",{}).get(a["ad"],{})
            for k in ("jokey","kilo","hp"):
                a[k]=h.get(k)
        r["series"]=[]
        clock=int(r["saat"][:2])*60+int(r["saat"][3:])
        for snap in sorted((v/"agf_kayit"/day).glob(r["hip"]+"_????UTC_ebayi.json")):
            hm=snap.name.split("_")[1][:4]
            t=(int(hm[:2])+3)*60+int(hm[2:])
            if 0<clock-t<=125:
                arr=read(snap).get(str(r["kosu"]),{})
                if arr:
                    r["series"].append([f"{t//60:02}:{t%60:02}",arr])
    days[day]=dict(plan=read(v/"plan"/f.name)["kosular"],cards=cards,morning=morning,
                   times=read(v/"agf_kayit"/day/"ilk_zaman.json"),finish=read(v/"denetim/sonuc"/f.name))
for path in sys.argv[1:]:
    raw=read(Path(path))
    hip=raw["hava"]["HIPODROMYERI"]
    for k in raw["kosular"]:
        d=datetime.datetime.strptime(k["TARIH"],"%d/%m/%Y").date().isoformat()
        if d in days and not days[d].get("program"):continue
        day=days.setdefault(d,dict(plan={},cards={},morning={},times={},finish={},program=True))
        day["plan"].setdefault(hip,{})[str(k["NO"])]=k["SAAT"]
        horses=[dict(ad=a["AD"],no=a["NO"],jokey=a.get("JOKEYADI"),kilo=a.get("KILO"),hp=a.get("HANDIKAP")) for a in k["atlar"] if not a.get("KOSMAZ")]
        day["cards"][f"{hip}|{k['NO']}"]=dict(saat=k["SAAT"],hip=hip,kosu=k["NO"],atlar=horses,tip=dict(tur=k["CINSDETAY_TR"],mesafe=k["MESAFE"],pist=k["PISTADI_TR"]))
(root/"web"/"archive.json").write_text(json.dumps(days,ensure_ascii=False,separators=(',',':')))
