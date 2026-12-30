"""Publish only pre-start predictions from the archive candidate."""

import json
import sys
import urllib.request
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import lightgbm as lgb
import numpy as np
from arsiv_egit import build, feature_block, probability

TR = ZoneInfo("Europe/Istanbul")
CITIES = {
    "ADANA": "Adana",
    "ANTALYA": "Antalya",
    "ISTANBUL": "İstanbul",
    "ANKARA": "Ankara",
    "BURSA": "Bursa",
    "IZMIR": "İzmir",
    "SANLIURFA": "Şanlıurfa",
    "DIYARBAKIR": "Diyarbakır",
    "ELAZIG": "Elazığ",
    "KOCAELI": "Kocaeli",
}


def fetch(path):
    req = urllib.request.Request(
        "https://ebayi.org/s/d/program/" + path, headers={"User-Agent": "Mozilla/5.0"}
    )
    with urllib.request.urlopen(req, timeout=15) as f:
        return json.load(f)


def runners(r):
    fields = {
        "kod": "KOD",
        "at": "AD",
        "yas": "YAS",
        "jokey": "JOKEYADI",
        "baba": "BABA",
        "antrenor": "ANTRENORADI",
        "sahip": "SAHIPADI",
        "kilo": "KILO",
        "hp": "HANDIKAP",
        "start": "START",
    }
    return [
        dict(
            tur=r["CINSDETAY_TR"],
            grup=r["GRUPKISA"],
            mesafe=r["MESAFE"],
            pist=r["PISTADI_TR"],
            **{k: str(a.get(v) or "") for k, v in fields.items()},
        )
        for a in r["atlar"]
        if not a.get("KOSMAZ")
    ]


def forecast(r, hip, now, state, model, surprise, scale):
    if r["TARIH"] != now.strftime("%d/%m/%Y") or r["SAAT"] <= now.strftime("%H:%M"):
        return None
    rows = runners(r)
    if len(rows) < 2 or len({a["at"] for a in rows}) != len(rows):
        return None
    state["partial"].advance(now.date().isoformat())
    x = feature_block(rows, hip, now.date().toordinal(), **state)
    raw = model.predict(x, raw_score=True, num_threads=2)
    p = probability(raw, np.array([len(rows)]), scale)
    special = surprise.predict(x, num_threads=2)
    return {
        "at": now.isoformat(),
        "start": r["SAAT"],
        "p": {a["at"]: round(float(q), 7) for a, q in zip(rows, p)},
        "kismi22": {a["at"]: state["partial"].stats.get(a["kod"], [0])[0] for a in rows},
        "special": [rows[i]["at"] for i in np.argsort(-special)],
        "riders": {a["at"]: a["jokey"] for a in rows},
    }


def main(folder, previous):
    meta = json.loads((folder / "ayar.json").read_text())
    model, surprise = [
        lgb.Booster(model_file=str(folder / (key + ".txt")))
        for key in ("arsiv", "surpriz")
    ]
    state = {}
    build(state)
    now = datetime.now(TR)
    day = now.date().isoformat()
    last = meta["dates"][-1]
    if last >= day:
        raise ValueError("Eğitim tarihi programdan önce olmalı")
    old = json.loads(previous.read_text()) if previous.exists() else {}
    cards = (
        old.get("cards", {})
        if old.get("day") == day and old.get("trained") == meta["trained"]
        else {}
    )
    prefix = now.strftime("%Y%m%d")
    try:
        cities = fetch(prefix + "/yarislar.json")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print("::warning::Program alınamadı", exc)
        cities = []
    for city in cities or []:
        key = city.get("KEY")
        if key not in CITIES:
            continue
        hip = CITIES[key]
        try:
            for race in fetch(prefix + "/full/" + key + ".json")["kosular"]:
                item = forecast(
                    race, hip, datetime.now(TR), state, model, surprise, meta["scale"]
                )
                if item:
                    cards[hip + "|" + str(race["NO"])] = item
        except (OSError, ValueError, KeyError, TypeError) as exc:
            print("::warning::", hip, exc)
    summary = {
        "day": day,
        "through": last,
        "trained": meta["trained"],
        "races": sum(meta["counts"]),
        "trials": len(meta["trials"]),
        "cards": cards,
    }
    print("Mobil aday tahminleri", len(cards))
    Path("mobil.json").write_text(
        json.dumps(summary, ensure_ascii=False, allow_nan=False)
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
