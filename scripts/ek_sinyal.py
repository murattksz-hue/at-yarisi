"""Mevcut modele dokunmadan ek özellikleri son dört günde karşılaştır."""

import csv
import gzip
import re
import sys
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ogrenme as m


def initials(name):
    words = re.findall("[A-ZÇĞİÖŞÜ]+", (name or "").upper().replace(" AP", ""))
    return (words[0][0], words[-1]) if len(words) >= 2 else None


def gear(value):
    return frozenset((value or "").split()) - {"DS", "AP"}


def history(first, last):
    d = first - timedelta(days=90)
    while d < last:
        file = m.V / "at_gecmisi" / str(d.year) / (d.isoformat() + ".csv.gz")
        if file.exists():
            with gzip.open(file, "rt", encoding="utf-8") as inp:
                for a in csv.DictReader(inp):
                    if a["tarih"] == d.isoformat() and a["sonuc"].isdigit():
                        yield d, a
        d += timedelta(days=1)


def enrich(races):
    days = sorted({date.fromisoformat(r["day"]) for r in races})
    past = list(history(days[0], days[-1]))
    for d in days:
        form = defaultdict(list)
        trainers = defaultdict(set)
        rides = defaultdict(list)
        previous = {}
        for when, a in past:
            age = (d - when).days
            if not 1 <= age <= 90:
                continue
            name = a["at"]
            previous[name] = a
            won = a["sonuc"] == "1"
            rides[name, initials(a["jokey"])].append(won)
            trainer = initials(a["antrenor"])
            if age <= 30:
                trainers[trainer].add(a["antrenor"])
                for window in (15, 30):
                    if age <= window:
                        form[trainer, window].append(won)
        day = d.isoformat()
        records = m.read(m.V / "hipodrom_sicil" / f"{day}_analiz.json")
        for race in races:
            if race["day"] != day:
                continue
            hip, no = race["key"].split("|")
            info = records.get(hip, {}).get(no, {}).get("atlar", {})
            workouts = m.read(m.V / "galop" / f"{day}_{hip}.json")
            for name, x in race["rows"].items():
                h = m.horse_record(info, name)
                trainer = initials(h.get("antrenor"))
                if trainer and len(trainers[trainer]) == 1:
                    for window in (15, 30):
                        data = form[trainer, window]
                        if data:
                            x[f"antrenor_{window}"] = mean(data)
                jk = initials(h.get("jokey"))
                pair = rides[name, jk]
                if jk and pair:
                    x["ikili_90"] = mean(pair)
                if name in previous and "taki" in h:
                    x["taki_degisti"] = int(
                        gear(previous[name]["taki"]) != gear(h["taki"])
                    )
                if h.get("kilo_fark_son") is not None:
                    x["kilo_fark"] = h["kilo_fark_son"]
                card = m.horse_record(workouts, name)
                if str(card.get("kosu")) == no:
                    times = m.timed_workouts(card.get("idmanlar",[]), d)
                    if len(times)>=2:
                        x["galop_fark"] = times[0]-times[1]


def evaluate(day):
    import lightgbm as lgb
    import numpy as np

    races = m.archive(day)
    enrich(races)
    split = sorted({r["day"] for r in races})[-4]
    train = [r for r in races if r["day"] < split]
    test = [r for r in races if r["day"] >= split]
    y = [int(a == r["winner"]) for r in train for a in r["rows"]]
    ends = np.cumsum([len(r["rows"]) for r in test])

    def measure(keys):
        model = lgb.train(
            dict(
                objective="binary",
                learning_rate=0.06,
                num_leaves=7,
                num_threads=2,
                min_data_in_leaf=25,
                verbosity=-1,
                deterministic=True,
                force_col_wise=True,
            ),
            lgb.Dataset(m.matrix(train, keys), label=y),
            num_boost_round=45,
        )
        preds = np.split(model.predict(m.matrix(test, keys), num_threads=2), ends[:-1])
        return mean(
            -m.math.log(m.norm(p)[list(r["rows"]).index(r["winner"])])
            for r, p in zip(test, preds)
        )

    base = [k for k in m.FEATURES if k not in ("galop_400", "pist_oran", "mesafe_degisim")]
    loss = measure(base)
    lines = [
        "# Ek sinyal deneyi",
        "",
        f"{len(train)} eğitim ve {len(test)} kontrol koşusu. Kontrol başlangıcı {split}.",
        f"Temel LightGBM log kaybı {loss:.4f}. Her satırda yalnızca bir özellik eklendi.",
        "Negatif fark iyileşmedir. Bu kısa arşiv deneyi otomatik model seçimine girmez.",
        "",
        "|Özellik|Kontrolde dolu at kaydı|Kayıp farkı|",
        "|---|---:|---:|",
    ]
    for k in [
        "galop_400",
        "galop_fark",
        "antrenor_15",
        "antrenor_30",
        "ikili_90",
        "taki_degisti",
        "kilo_fark",
        "pist_oran",
        "mesafe_degisim",
    ]:
        count = sum(x.get(k) is not None for r in test for x in r["rows"].values())
        delta = f"{measure(base+[k])-loss:+.4f}" if count and len({x[k] for r in train for x in r["rows"].values() if x.get(k) is not None})>1 else "—"
        lines.append(f"|{k}|{count}|{delta}|")
    lines += [
        "",
        "Antrenör ve jokey eşleştirmesi ilk harf ve soyada dayanır, adaş riski vardır. Antrenör için son 30 günde birden çok eşleşme elenir. İkili ve takı geçmişi 90 günle sınırlıdır. Galop farkı son iki farklı idman günündeki 400 metre sürelerinin saniye cinsinden farkıdır. Kaynak puanı kullanılmaz.",
    ]
    (m.V / "denetim" / "SINYAL.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    evaluate(sys.argv[1])
