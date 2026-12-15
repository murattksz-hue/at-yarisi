"""Yarış öncesi tahmin, kronolojik doğrulama ve günlük model karnesi."""

import csv
import gzip
import json
import math
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from statistics import mean, stdev

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
V = ROOT / "veri"
OUT = V / "ogrenme"
TR = timezone(timedelta(hours=3))
WINDOWS = (60, 30, 15, 10, 5)
BASE = [
    "A",
    "P",
    "v9",
    "h2h",
    "kilo",
    "hp",
    "jokey_degisti",
    "apranti",
    "ort_sira_8",
    "mesafe_degisim",
    "mesafe",
    "pist_oran",
    "galop_400",
    "alan",
]
FLOW = [f"{k}{w}" for w in WINDOWS for k in ("agf", "g")] + [
    "agf_artis",
    "g_dusus",
    "uyumsuzluk",
    "favori_degisti",
    "ani_dusus",
]
FEATURES = BASE + FLOW
ARMS = ["A", "B", "C", "D"]


def read(path):
    return json.loads(path.read_text()) if path.exists() else {}


def write(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, allow_nan=False, indent=1))
    tmp.replace(path)


def num(x):
    try:
        n = float(str(x).replace(",", "."))
        return n if math.isfinite(n) else None
    except (ValueError, TypeError):
        return None


def norm(p):
    v = np.maximum(np.asarray(p, float), 1e-7)
    return (v / v.sum()).tolist()


def start(day, race):
    return datetime.fromisoformat(day + "T" + race["saat"]).replace(tzinfo=TR)


def snapshots(day, race, cutoff):
    hip = race["hip"]
    t = start(day, race)
    files = {}
    for f in (V / "agf_kayit" / day).glob(f"{hip}_????UTC_ebayi.json"):
        hm = f.name[len(hip) + 1 : len(hip) + 5]
        if not hm.isdigit():
            continue
        dt = datetime.strptime(day + hm, "%Y-%m-%d%H%M").replace(tzinfo=timezone.utc)
        minutes = int((t - dt).total_seconds() / 60)
        if dt <= cutoff and minutes > 0:
            files[minutes] = f
    result = {}
    for w in WINDOWS:
        # En fazla iki dakika gecikme, daha yeni görüntüyle eski boşluk doldurulmaz.
        valid = [m for m in files if w - 2 <= m <= w + 3]
        if valid:
            m = min(valid, key=lambda m: (abs(w - m), -m))
            result[w] = (m, read(files[m]).get(str(race["kosu"]), {}))
    return result


def movement(name, snaps):
    x, odds, shares, leaders = {}, [], [], []
    for w in WINDOWS:
        data = snaps.get(w, (None, {}))[1]
        agf, g = {}, {}
        for horse, row in data.items():
            if row[3]:
                continue
            a = [num(v) for v in row[:2] if (num(v) or 0) > 0]
            if a:
                agf[horse] = mean(a) / 100
            if (num(row[2]) or 0) >= 1:
                g[horse] = 1 / num(row[2])
        x[f"agf{w}"] = agf.get(name)
        x[f"g{w}"] = 1 / g[name] if name in g else None
        if name in g:
            odds.append(1 / g[name])
        if name in agf:
            shares.append(agf[name])
        market = agf or g
        if market:
            leaders.append(max(market, key=market.get))
        if name in agf and name in g:
            x["uyumsuzluk"] = agf[name] - g[name] / sum(g.values())
    if len(odds) >= 2:
        x["g_dusus"] = 1 - odds[-1] / odds[0]
        x["ani_dusus"] = max(1 - b / a for a, b in zip(odds, odds[1:]))
    if len(shares) >= 2:
        x["agf_artis"] = shares[-1] - shares[0]
    if len(leaders) >= 2:
        x["favori_degisti"] = int(len(set(leaders)) > 1)
    return x


def horse_record(records, name):
    if name in records:
        return records[name]
    candidates = [
        row
        for key, row in records.items()
        if re.sub(r" \([A-Z]{2,3}\)$", "", key) == name
    ]
    return candidates[0] if len(candidates) == 1 else {}


def timed_workouts(workouts, before):
    # Kaynak puanı güncellenebilir. Yalnızca önceki tarihli 400 m süreleri.
    times = {}
    for b in workouts:
        try:
            when = datetime.strptime(b["tarih"], "%d.%m.%Y").date()
        except (KeyError, TypeError, ValueError):
            continue
        seconds = num((b.get("split") or {}).get("400"))
        if when < before and b.get("tur") == "Galop" and seconds and seconds > 0:
            times.setdefault(when, seconds)
    return [times[d] for d in sorted(times, reverse=True)]


def features(day, race, cutoff):
    t = start(day, race)
    created = datetime.fromisoformat(race["olusturma_tr"])
    if not (created <= cutoff < t and 0 < race["goruntu_koşuya_dk"] <= 20):
        return
    snaps = snapshots(day, race, cutoff)
    hip, no = race["hip"], str(race["kosu"])
    info = read(V / "hipodrom_sicil" / f"{day}_analiz.json").get(hip, {}).get(no, {})
    group = info.get("grup", {})
    tip = race.get("tip") or {}
    surface = group.get("zemin") or tip.get("pist")
    dist = num(group.get("mesafe") or tip.get("mesafe"))
    training = read(V / "galop" / f"{day}_{hip}.json")
    rows = {}
    for a in race["atlar"]:
        name = a["ad"]
        h = horse_record(info.get("atlar", {}), name)
        card = horse_record(training, name)
        workouts = card.get("idmanlar", []) if str(card.get("kosu", no)) == no else []
        times = timed_workouts(workouts, t.date())
        n, wins, _ = h.get("zemin_sicil", {}).get(surface, [0, 0, 0])
        x = {k: num(h.get(k)) for k in BASE}
        x.update(
            A=a["p_birlesik10"],
            P=a["p_piyasa10"],
            v9=a.get("p_v9_agfsiz"),
            h2h=a.get("h2h"),
            mesafe=dist,
            alan=len(race["atlar"]),
            pist_oran=wins / n if n else None,
            galop_400=times[0] if times else None,
            jokey=h.get("jokey"),
        )
        for k in ("jokey_degisti", "apranti"):
            x[k] = int(h[k]) if h.get(k) is not None else None
        x.update(movement(name, snaps))
        rows[name] = x
    groups = [
        f"{k}={v}"
        for k, v in [
            ("aile", tip.get("aile")),
            ("irk", tip.get("irk")),
            ("pist", surface),
        ]
        if v and v != "?"
    ]
    return dict(
        day=day,
        key=f"{hip}|{no}",
        groups=groups,
        rows=rows,
        minutes={str(w): m for w, (m, _) in snaps.items()},
        risk=race.get("surpriz_riski"),
        risk_p=race.get("surpriz_p"),
    )


def outcomes(extra=True):
    out = defaultdict(dict)
    with (V / "para_takip.csv").open() as f:
        for a in csv.DictReader(f):
            if str(a["sonuc"]).isdigit() and int(a["sonuc"]) > 0:
                out[a["tarih"], a["hip"] + "|" + a["kosu"]][a["at"]] = (
                    int(a["sonuc"]),
                    num(a["kesin"]),
                )
    if extra:
        for path in sorted((V / "denetim" / "sonuc").glob("????-??-??.json")):
            for key, verified in read(path).items():
                current = out[path.stem, key]
                # Çelişen sonuçlar otomatik olarak birleştirilmez.
                if any(
                    name not in verified or verified[name][0] != v[0]
                    for name, v in current.items()
                ):
                    out[path.stem, key] = {}
                    continue
                out[path.stem, key] = {
                    name: (rank, price or current.get(name, (None, None))[1])
                    for name, (rank, price) in verified.items()
                }
    return out


def label(r, results):
    finish = results.get((r["day"], r["key"]), {})
    winners = [a for a, (rank, _) in finish.items() if rank == 1]
    starters = {name for name, (rank, _) in finish.items() if rank != "Koşmaz"}
    if (
        len(winners) != 1
        or not starters.issubset(r["rows"])
        or not set(r["rows"]).issubset(finish)
    ):
        return
    if len(starters) < 2:
        return
    # Koşmazları negatif etiket sayma. Orijinal canlı kaydı değiştirme.
    keep = [i for i, name in enumerate(r["rows"]) if name in starters]
    result = dict(r, winner=winners[0], payout=finish[winners[0]][1], finish=finish)
    if len(keep) != len(r["rows"]):
        result["rows"] = {a: dict(x) for a, x in r["rows"].items() if a in starters}
        if "p" in r:
            result["p"] = {k: norm([ps[i] for i in keep]) for k, ps in r["p"].items()}
        result["withdrawn"] = True
    return result


def archive(day):
    results = outcomes()
    races = []
    for f in sorted((V / "tahminler_10dk").glob("????-??-??.json")):
        if f.stem > day:
            continue
        saved = read(OUT / "canli" / f.name)
        for key, race in read(f)["kosular"].items():
            if key in saved:
                r = saved[key]
                if datetime.fromisoformat(r["created"]) < datetime.fromisoformat(
                    r["start"]
                ):
                    if item := label(r, results):
                        races.append(dict(item))
                continue
            r = features(f.stem, race, start(f.stem, race) - timedelta(minutes=4))
            if r and (item := label(r, results)):
                races.append(item)
    return races


def matrix(races, keys):
    return np.array(
        [[x.get(k) for k in keys] for r in races for x in r["rows"].values()], float
    )


def fit(races):
    import lightgbm as lgb
    from catboost import CatBoostClassifier

    y = [int(a == r["winner"]) for r in races for a in r["rows"]]
    cat = CatBoostClassifier(
        iterations=60,
        depth=4,
        learning_rate=0.08,
        random_seed=31,
        thread_count=2,
        verbose=False,
        allow_writing_files=False,
    )
    cat.fit(matrix(races, FEATURES), y)
    models = {"B": (cat, FEATURES)}
    params = dict(
        objective="binary",
        learning_rate=0.06,
        num_leaves=7,
        num_threads=2,
        min_data_in_leaf=25,
        verbosity=-1,
        deterministic=True,
        force_col_wise=True,
    )

    def tree(data, keys):
        target = [int(a == r["winner"]) for r in data for a in r["rows"]]
        return lgb.train(
            params, lgb.Dataset(matrix(data, keys), label=target), num_boost_round=45
        )

    for arm, keys in [("C", FEATURES), ("D", ["P"] + FLOW), ("taban", BASE)]:
        models[arm] = (tree(races, keys), keys)
    for group in sorted({g for r in races for g in r["groups"]}):
        sub = [r for r in races if group in r["groups"]]
        if len(sub) >= 50:
            models[group] = (tree(sub, FEATURES), FEATURES)
    return models


def predict(models, r):
    p = {k: norm([x[k] for x in r["rows"].values()]) for k in ("A", "P")}
    rows = list(r["rows"].values())
    p["son_piyasa"] = p["P"]
    for w in (5, 10):
        values = [x.get(f"agf{w}") for x in rows]
        if all(values):
            p["son_piyasa"] = norm(values)
            break
        odds = [x.get(f"g{w}") for x in rows]
        if all(odds):
            p["son_piyasa"] = norm([g**-1.05 for g in odds])
            break
    for name, (model, keys) in models.items():
        if "=" in name and name not in r["groups"]:
            continue
        x = matrix([r], keys)
        v = (
            model.predict_proba(x, thread_count=2)[:, 1]
            if name == "B"
            else model.predict(x, num_threads=2)
        )
        p[name] = norm(v)
    specialists = [p[g] for g in r["groups"] if g in p]
    p["S"] = norm(np.mean([p["C"]] + specialists, axis=0))
    return p


def blend(p, weights):
    return norm(sum(np.array(p[k]) * w for k, w in weights.items()))


def loss(r, arm):
    i = list(r["rows"]).index(r["winner"])
    return -math.log(max(r["p"][arm][i], 1e-9))


def better(rows, arm, baseline, minimum):
    # Aynı günün yarışları bağımsız olmayabilir. Günlük eşli farkları kullan.
    days = defaultdict(list)
    for r in rows:
        days[r["day"]].append(loss(r, baseline) - loss(r, arm))
    gains = [mean(x) for x in days.values()]
    return (
        len(rows) >= minimum
        and len(gains) >= 4
        and mean(gains) > 0.005 + 2 * stdev(gains) / math.sqrt(len(gains))
    )


def train(races):
    days = sorted({r["day"] for r in races})
    if len(days) < 12:
        raise ValueError("Eğitim için en az 12 gün gerekli")
    train_set = [r for r in races if r["day"] < days[-7]]
    calibration = [r for r in races if days[-7] <= r["day"] < days[-4]]
    test = [r for r in races if days[-4] <= r["day"]]
    models = fit(train_set)
    for r in calibration + test:
        r["p"] = predict(models, r)
    scores = {k: mean(loss(r, k) for r in calibration) for k in ARMS + ["S"]}
    weights = dict(
        zip(
            scores,
            norm([math.exp(-10 * (s - min(scores.values()))) for s in scores.values()]),
        )
    )
    for r in test:
        r["p"]["E"] = blend(r["p"], weights)
    passed = [
        k
        for k in ["B", "C", "D", "S", "E"]
        if all(better(test, k, base, 40) for base in ["A", "P", "son_piyasa"])
    ]
    meta = dict(
        weights=weights,
        passed=passed,
        groups=[k for k in models if "=" in k],
        counts=[len(train_set), len(calibration), len(test)],
        dates=[days[0], days[-7], days[-4], days[-1]],
    )
    return meta, test


def rank(r, arm):
    order = np.argsort(-np.array(r["p"][arm]), kind="stable").tolist()
    return order.index(list(r["rows"]).index(r["winner"])) + 1


def report(rows, title):
    lines = ["# " + title, "", f"Puanlanan koşu sayısı **{len(rows)}**", ""]
    if not rows:
        return lines + ["Henüz kesinleşmiş, tam eşleşen koşu yok."]
    lines += [
        "|Model|N|İlk 1|İlk 3|İlk 5|Sürpriz ilk 3|Log kayıp|Piyasadan fark|Maliyet / brüt dönüş (TL)|",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for k in sorted({k for r in rows for k in r["p"]}):
        sub = [r for r in rows if k in r["p"]]
        ranks = [rank(r, k) for r in sub]
        hits = [f"{100*mean(i<=n for i in ranks):.1f}%" for n in (1, 3, 5)]
        surprises = [i for i, r in zip(ranks, sub) if r["rows"][r["winner"]]["P"] < 0.1]
        paid = [
            r for r in sub if r["payout"] and r["payout"] > 0 and not r.get("withdrawn")
        ]
        gross = sum(r["payout"] for r in paid if rank(r, k) == 1)
        avg = mean(loss(r, k) for r in sub)
        diff = avg - mean(loss(r, "P") for r in sub)
        lines.append(
            f"|{k}|{len(sub)}|"
            + "|".join(hits)
            + f"|{sum(i<=3 for i in surprises)}/{len(surprises)}|{avg:.4f}|{diff:+.4f}|{len(paid)} / {gross:.2f}|"
        )
    lines += [
        "",
        "Her koşuda ilk seçime 1 TL varsayımı. Ganyanı eksik veya tahminden sonra koşmaz çıkan yarışlar maliyet ve dönüşe katılmaz.",
        "Negatif fark piyasadan daha düşük kayıp gösterir. Sürpriz eşiği piyasa olasılığının %10 altında olmasıdır.",
        "",
        "## Risk ve hatalar",
        "",
    ]
    for level in ("düşük", "orta", "yüksek"):
        sub = [r for r in rows if r["risk"] == level and r["risk_p"] is not None]
        if sub:
            z = [(r["risk_p"], int(r["rows"][r["winner"]]["P"] < 0.1)) for r in sub]
            lines.append(
                f"- {level} ({len(z)}) beklenen %{100*mean(p for p,y in z):.1f}, gerçekleşen %{100*mean(y for p,y in z):.1f}, Brier {mean((p-y)**2 for p,y in z):.3f}"
            )
    arm = "aktif" if "aktif" in rows[0]["p"] else "E"
    misses = [r for r in rows if rank(r, arm) > 3]
    patterns = Counter(g for r in misses for g in r["groups"])
    lines += [
        "",
        f"İlk üç dışında kalan {len(misses)} kazananın grupları (grup içi kaçan / toplam)",
        "",
    ]
    for g, n in patterns.most_common():
        lines.append(f"- {g} {n}/{sum(g in r['groups'] for r in rows)}")
    lines += ["", "## Sürpriz kazananlar", ""]
    surprises = [r for r in rows if r["rows"][r["winner"]]["P"] < 0.1]
    for k in (
        "hp",
        "kilo",
        "jokey_degisti",
        "galop_400",
        "agf_artis",
        "g_dusus",
        "ani_dusus",
    ):
        pairs = []
        for r in surprises:
            val = r["rows"][r["winner"]].get(k)
            others = [
                x[k]
                for a, x in r["rows"].items()
                if a != r["winner"] and x.get(k) is not None
            ]
            if val is not None and others:
                pairs.append(val - mean(others))
        if pairs:
            lines.append(
                f"- {k} için diğer atların ortalamasından fark {mean(pairs):+.3f} ({len(pairs)} koşu)"
            )
    if not surprises:
        lines.append("Sürpriz kazanan yok.")
    lines += [
        "",
        "## Koşu incelemesi",
        "",
        "Sırasıyla kazanan ve modelin ilk tercihi için gözlenen farklar. Nedensellik göstermez.",
        "",
    ]
    for r in rows:
        names = list(r["rows"])
        pick = names[int(np.argmax(r["p"][arm]))]
        fav = names[int(np.argmax(r["p"]["P"]))]
        win = r["winner"]
        lines.append(
            f"- {r['day']} {r['key'].replace('|',' ')} · {win} ({rank(r,arm)}. sıra), seçim {pick} ({r['finish'][pick][0]}.), piyasa favorisi {fav} ({r['finish'][fav][0]}.)"
        )
        for other in dict.fromkeys([pick, fav]):
            if other == win:
                continue
            a, b = r["rows"][win], r["rows"][other]
            keys = [
                "P",
                "hp",
                "jokey",
                "kilo",
                "pist_oran",
                "mesafe_degisim",
                "galop_400",
                "agf_artis",
                "g_dusus",
                "uyumsuzluk",
            ]
            lines.append(
                f"  - {win} / {other} · "
                + ", ".join(
                    (
                        f"{k} {a[k]} / {b[k]}"
                        if isinstance(a[k], str)
                        else f"{k} {a[k]:.3g} / {b[k]:.3g}"
                    )
                    for k in keys
                    if a.get(k) is not None and b.get(k) is not None and a[k] != b[k]
                )
            )
    return lines


def weekly(day):
    folder = OUT / "surum" / day
    if (folder / "model.json").exists():
        return
    races = archive(day)
    meta, test = train(races)
    # Test ve kalibrasyon koşularını yeniden eğitime katmadan aynı modeli dondur.
    samples = [
        {k: r[k] for k in ("rows", "groups", "winner", "day")}
        for r in races
        if r["day"] < meta["dates"][1]
    ]
    folder.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(samples, ensure_ascii=False, allow_nan=False).encode()
    (folder / "egitim.json.gz").write_bytes(gzip.compress(raw, mtime=0))
    lines = report(test, "Kronolojik kontrol · " + day)
    lines += [
        "",
        "## Özellik kontrolü",
        "",
        "LightGBM'de her özelliği sırayla koşu içinde bir at kaydırınca log kayıptaki değişim. Negatif değer zarara işaret edebilir.",
        "",
    ]
    model = fit(samples)["C"][0]
    x = matrix(test, FEATURES)
    ends = np.cumsum([len(r["rows"]) for r in test])
    shifts = np.concatenate(
        [np.roll(np.arange(a, b), 1) for a, b in zip([0] + list(ends[:-1]), ends)]
    )
    for j, key in enumerate(FEATURES):
        if np.isnan(x[:, j]).all():
            lines.append(f"- {key} ölçülmedi")
            continue
        changed = x.copy()
        changed[:, j] = x[shifts, j]
        ps = np.split(model.predict(changed, num_threads=2), ends[:-1])
        delta = mean(
            -math.log(norm(p)[list(r["rows"]).index(r["winner"])]) - loss(r, "C")
            for p, r in zip(ps, test)
        )
        lines.append(f"- {key} {delta:+.4f}")
    (folder / "TEST.md").write_text("\n".join(lines) + "\n")
    write(folder / "model.json", meta)
    print(meta)


def version(day):
    return max(
        (
            p.parent.name
            for p in (OUT / "surum").glob("*/model.json")
            if p.parent.name < day
        ),
        default=None,
    )


def load_models(v):
    folder = OUT / "surum" / v
    return fit(json.loads(gzip.decompress((folder / "egitim.json.gz").read_bytes())))


def temperature(ps, power):
    """Pozitif üs sıralamayı korur. Her koşunun toplamı birdir."""
    if (
        not 0.5 <= power <= 1.5
        or not ps
        or any(not math.isfinite(p) or p < 0 for p in ps)
    ):
        raise ValueError("Geçersiz olasılık veya katsayı")
    scaled = [p**power for p in ps]
    total = sum(scaled)
    if total <= 0:
        raise ValueError("Boş olasılık dağılımı")
    return [p / total for p in scaled]


def apply_calibration(p, day, state):
    # A ile eğitilen katsayı diğer model ailelerine aktarılmaz.
    if not state or state["through"] >= day:
        return {}
    candidate = temperature(p["A"], state["power"])
    p["A_kalibre"] = candidate
    if state["enabled"]:
        p["aktif"] = candidate
    return dict(state)


def live(day, key):
    path = OUT / "canli" / (day + ".json")
    saved = read(path)
    if key in saved:
        return
    race = read(V / "tahminler_10dk" / (day + ".json")).get("kosular", {}).get(key)
    now = datetime.now(TR)
    if not race or not timedelta(0) < start(day, race) - now <= timedelta(minutes=5):
        return
    r = features(day, race, now)
    if not r:
        return
    v = version(day)
    active = read(OUT / "aktif.json")
    models = load_models(v) if v else {}
    p = predict(models, r)
    if v:
        p["E"] = blend(p, read(OUT / "surum" / v / "model.json")["weights"])
    old = active.get("version")
    if old:
        q = p if old == v else predict(load_models(old), r)
        if "E" not in q:
            q["E"] = blend(q, read(OUT / "surum" / old / "model.json")["weights"])
        p["aktif"] = q[active["arm"]]
    else:
        p["aktif"] = p["A"]
    calibration = {}
    if not old:
        calibration = apply_calibration(
            p, day, read(V / "denetim" / "kalibrasyon.json")
        )
    frozen = datetime.now(TR)
    if frozen >= start(day, race):
        return
    order = np.argsort(-np.array(p["aktif"]), kind="stable")
    picks = [list(r["rows"])[i] for i in order[: race.get("liste_uzunlugu") or 3]]
    saved[key] = dict(
        r,
        p=p,
        version=v,
        active=active,
        calibration=calibration,
        created=frozen.isoformat(),
        start=start(day, race).isoformat(),
        liste=picks,
    )
    write(path, saved)
    lines = [
        f"# Yarış öncesi seçimler · {day}",
        "",
        "|Koşu|Kayıt (TSİ)|Model|Risk|Aktif ilk tercih|Kalibrasyon adayı|Sıralı liste|",
        "|---|---|---|---|---|---|---|",
    ]
    for k, row in saved.items():
        arm = row["active"].get("arm", "A")
        if row.get("calibration", {}).get("enabled"):
            arm = "A_kalibre"
        candidate = (
            f"%{100*max(row['p']['A_kalibre']):.1f}" if "A_kalibre" in row["p"] else "—"
        )
        lines.append(
            f"|{k.replace('|', ' ')}|{row['created'][11:19]}|{arm}|{row['risk']}|%{100*max(row['p']['aktif']):.1f}|{candidate}|{' · '.join(row['liste'])}|"
        )
    path.with_suffix(".md").write_text("\n".join(lines) + "\n")


def decision(rows, passed):
    eligible = [
        k
        for k in passed
        if all(better(rows, k, b, 50) for b in ("P", "son_piyasa", "A", "aktif"))
    ]
    return min(eligible, key=lambda k: mean(loss(r, k) for r in rows), default=None)


def nightly(day, final=True):
    results = outcomes()
    v = version(day)
    active = read(OUT / "aktif.json")
    paired, today = [], []
    for f in sorted((OUT / "canli").glob("*.json")):
        if f.stem > day or (v and f.stem <= v and f.stem != day):
            continue
        for raw in read(f).values():
            if datetime.fromisoformat(raw["created"]) >= datetime.fromisoformat(
                raw["start"]
            ):
                continue
            r = label(raw, results)
            if not r:
                continue
            if f.stem == day:
                today.append(r)
            if (
                v
                and r["version"] == v
                and r["active"] == active
                and not r.get("withdrawn")
            ):
                paired.append(r)
    meta = read(OUT / "surum" / str(v) / "model.json")
    winner = decision(paired, meta.get("passed", [])) if final else None
    if winner:
        active = dict(version=v, arm=winner, since=day)
        write(OUT / "aktif.json", active)
    folder = OUT / "karne"
    folder.mkdir(parents=True, exist_ok=True)
    lines = report(today, "Canlı karne · " + day)
    total = len(read(V / "tahminler_10dk" / (day + ".json")).get("kosular", {}))
    lines += [
        "",
        f"Kaynakta {total} koşu, dondurulan {len(read(OUT/'canli'/(day+'.json')))}, puanlanan {len(today)}.",
        f"Aday sürüm {v}, eşli canlı örnek {len(paired)}, sonraki aktif seçim {active or 'A'}.",
    ]
    (folder / (day + ".md")).write_text("\n".join(lines) + "\n")
    if not final:
        return
    if not v or (datetime.fromisoformat(day) - datetime.fromisoformat(v)).days >= 7:
        weekly(day)


if __name__ == "__main__":
    mode, day, *args = sys.argv[1:]
    datetime.strptime(day, "%Y-%m-%d")
    {
        "rapor": lambda d: nightly(d, False),
        "canli": live,
        "gece": nightly,
        "egit": weekly,
    }[mode](day, *args)
