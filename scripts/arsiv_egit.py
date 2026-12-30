"""Rolling history. Only prior days update features."""

import csv
import gzip
import json
import os
import re
import sys
from collections import Counter, defaultdict
from datetime import date, datetime
from pathlib import Path

import lightgbm as lgb
import numpy as np

V = Path(__file__).resolve().parents[1] / "veri"
families = ["Grup", "KV", "Satış", "Maiden", "Şartlı", "Handikap", "Diğer"]


def family(s):
    for i, pattern in enumerate(
        [
            r"G ?[123]\b",
            "KV",
            "SATI",
            "MAIDEN|MAİDEN|ŞARTLI ?-?19",
            "ŞARTLI",
            "HANDİKAP|HANDIKAP",
        ]
    ):
        if re.search(pattern, s.upper()):
            return i
    return 6


def number(v):
    try:
        return float(str(v).replace(",", "."))
    except ValueError:
        return 0.0


def history():
    for path in sorted(V.glob("at_gecmisi/*/*.csv.gz")):
        with gzip.open(path, "rt") as f:
            yield path.name[:10], list(csv.DictReader(f))


def feature_block(rs, hip, now, stats, form, updates=None, partial=None):
    n = len(rs)
    r = rs[0]
    f = family(r["tur"])
    m = number(r["mesafe"])
    surface = r["pist"]
    band = 0 if m <= 1400 else 1 if m < 1800 else 2
    odds = [number(a.get("ganyan", "")) for a in rs]
    total = sum(1 / o for o in odds if o > 0)
    features = []
    for idx, a in enumerate(rs):
        h = a["kod"] or a["at"]
        j, tr, sire, owner = [
            a[k].upper().replace("İ", "I").replace("̇", "")
            for k in ("jokey", "antrenor", "baba", "sahip")
        ]
        keys = [
            h,
            (h, surface),
            (h, band),
            (h, j),
            j,
            tr,
            sire,
            owner,
            (j, tr),
            (sire, band),
            (sire, surface),
            (j, hip),
        ]
        age = a["yas"].split()
        kg = number(a["kilo"])
        hp = number(a["hp"])
        row = [
            hp,
            kg,
            number(a["start"]) / n,
            number(age[0].rstrip("y")) if age else 0,
            int(bool(age) and age[-1] in ("d", "k")),
            m,
            n,
            f,
            int("A" in r["grup"]),
            int(surface == "Kum"),
            int(surface == "Sentetik"),
        ]
        for i, key in enumerate(keys):
            count, wins, places, exp = stats[i, key]
            row.extend(
                [
                    count,
                    (wins + 1) / (count + 10),
                    (places + 3) / (count + 10),
                    (wins + 3) / (exp + 3),
                ]
            )
        prev = form[h]
        row.extend(
            [
                now - prev[-1][0],
                kg - prev[-1][1],
                m - prev[-1][2],
                int(j == prev[-1][3]),
            ]
            if prev
            else [-1, 0, 0, 0]
        )
        for limit in (1, 3, 6):
            sub = prev[-limit:]
            for col in (4, 5, 6):
                row.append(sum(x[col] for x in sub) / len(sub) if sub else -1)
        features.append(row)
        if updates is None:
            continue
        odd = odds[idx]
        rank = number(a["sonuc"]) or n
        prob = 1 / odd / total if odd > 0 else 1 / n
        updates.append(
            (h, keys, rank, (now, kg, m, j, prob, 1 - (rank - 1) / (n - 1), hp))
        )
    x = np.array(features, dtype="f")
    z = x[:, [0, 1, 12, 13, 28, 32, 36, 40, 63, 64, 66, 67, 68, 69, 70]]
    base = np.column_stack([x, z - z.mean(0), z - z.max(0)])
    if partial is None:
        return base
    return np.column_stack([base, partial.block(rs, now)])


def build(state=None):
    if __package__:
        from .kismi22 import History
    else:
        from kismi22 import History
    partial = History(V)
    stats = defaultdict(lambda: [0, 0, 0, 0.0])
    form = defaultdict(list)
    races = []
    blocks = []
    skipped = Counter()
    last = ""
    for day, rows in history():
        if not rows:
            continue
        assert day > last
        last = day
        now = date.fromisoformat(day).toordinal()
        partial.advance(day)
        partial.remember(rows)
        updates = []
        groups = defaultdict(list)
        for r in rows:
            assert r["tarih"] == day
            groups[r["hip"], r["kosu"]].append(r)
        for (hip, no), rs in groups.items():
            n = len(rs)
            if n < 2 or sum(a["sonuc"] == "1" for a in rs) != 1:
                skipped["invalid_winner_or_field"] += 1
                continue
            if len({a["kod"] or a["at"] for a in rs}) != n:
                skipped["duplicate"] += 1
                continue
            r = rs[0]
            f = family(r["tur"])
            odds = [number(a["ganyan"]) for a in rs]
            win = next(i for i, a in enumerate(rs) if a["sonuc"] == "1")
            races.append([day, hip, no, f, win, odds[win], [a["at"] for a in rs]])
            blocks.append(feature_block(rs, hip, now, stats, form, updates, partial))
        for h, keys, rank, item in updates:
            form[h].append(item)
            for i, key in enumerate(keys):
                v = stats[i, key]
                v[0] += 1
                v[1] += rank == 1
                v[2] += rank <= 3
                v[3] += item[4]
    if state is not None:
        state.update(stats=stats, form=form, partial=partial)
    print(
        "coverage",
        len(races),
        Counter(r[0][:4] for r in races),
        skipped,
        races[-1][:6],
        flush=True,
    )
    return np.vstack(blocks), races, skipped


def probability(scores, lengths, scale):
    z = np.exp(scores * scale)
    return z / np.repeat(np.add.reduceat(z, np.r_[0, np.cumsum(lengths)[:-1]]), lengths)


def metrics(rows):
    if not rows:
        return None
    rank = []
    surprise = []
    losses = []
    for r, p in rows:
        w = r[4]
        place = 1 + sum(
            q > p[w] or (q == p[w] and name < r[-1][w]) for q, name in zip(p, r[-1])
        )
        rank.append(place)
        if r[5] >= 10:
            surprise.append(place)
        losses.append(-np.log(max(1e-10, p[w])))
    return [
        len(rank),
        *[sum(i <= n for i in rank) for n in (1, 3, 5)],
        sum(i <= 3 for i in surprise),
        len(surprise),
        round(float(np.mean(losses)), 5),
    ]


def split(races):
    days = sorted({r[0] for r in races})
    if len(days) < 365:
        raise ValueError("Arşiv eksik")
    dates = np.array([r[0] for r in races])
    return tuple(map(int, dates.searchsorted([days[-210], days[-30]])))


def fit(x, y, end, leaves, rounds):
    params = {
        "objective": "binary",
        "learning_rate": 0.065,
        "num_leaves": leaves,
        "min_data_in_leaf": 100,
        "max_bin": 63,
        "verbosity": -1,
        "num_threads": 2,
        "force_col_wise": True,
        "seed": 42,
    }
    return lgb.train(
        params, lgb.Dataset(x[:end], label=y[:end]), num_boost_round=rounds
    )


def search(x, y, s, a, b):
    # Each tree sequence is reused for multiple checkpoints and temperatures.
    lengths = np.diff(s)[a:b]
    win = y[s[a] : s[b]] == 1
    trials = []
    for leaves in [15, 31, 63]:
        model = fit(x, y, s[a], leaves, 240)
        stale = 0
        best = float("inf")
        for it in range(40, 241, 40):
            raw = model.predict(
                x[s[a] : s[b]], raw_score=True, num_iteration=it, num_threads=2
            )
            for scale in [0.7, 0.8, 0.9, 1, 1.1]:
                p = probability(raw, lengths, scale)
                loss = float(-np.log(p[win]).mean())
                if not np.isfinite(loss):
                    raise ValueError("Geçersiz kayıp")
                trials.append((loss, leaves, it, scale))
            score = min(trials[-5:])[0]
            if score < best - 0.0001:
                best = score
                stale = 0
            else:
                stale += 1
            if stale >= 2:
                break
        print("Yaprak", leaves, "doğrulama", best, flush=True)
    return sorted(trials)


def main(out):
    out.mkdir(exist_ok=True, parents=True)
    x, races, skip = build()
    a, b = split(races)
    lens = np.array([len(r[-1]) for r in races])
    s = np.r_[0, np.cumsum(lens)]
    y = np.zeros(len(x), dtype="i")
    y[s[:-1] + [r[4] for r in races]] = 1
    assert s[-1] == len(x) and not np.isinf(x).any()
    if __package__:
        from .kismi22 import WIDTH
    else:
        from kismi22 import WIDTH
    base = x[:, :-(WIDTH+1)]
    assert np.isfinite(base).all()
    print("Kısmi veri bulunan start", int((x[:, -(WIDTH+1)] > 0).sum()))
    trials = search(x, y, s, a, b)
    loss, leaves, it, scale = trials[0]
    rare = y * np.repeat([r[5] >= 10 for r in races], lens)

    # Test predictions are produced before the final refit on all available days.
    def test_scores(target, l, t):
        return fit(x, target, s[b], l, t).predict(
            x[s[b] :], raw_score=True, num_threads=2
        )

    raw = test_scores(y, leaves, it)
    p = probability(raw, lens[b:], scale)
    old = fit(base, y, s[b], leaves, it).predict(base[s[b]:], raw_score=True, num_threads=2)
    previous = probability(old, lens[b:], scale)
    surprise = test_scores(rare, 15, 90)
    groups = defaultdict(list)
    files = {}
    picks = []
    for i, r in enumerate(races[b:], b):
        day, hip, no, f, w, odd, names = r
        sl = slice(s[i] - s[b], s[i + 1] - s[b])
        ph = p[sl]
        groups["Aynı ayarlar · kısmi girdiler hariç"].append((r, previous[sl]))
        groups["Arşiv"].append((r, ph))
        groups["Grup · " + families[f]].append((r, ph))
        if day not in files:
            path = V / "tahminler_10dk" / (day + ".json")
            files[day] = (
                json.loads(path.read_text())["kosular"] if path.exists() else {}
            )
        card = files[day].get(hip + "|" + no)
        if not card:
            continue

        if datetime.fromisoformat(card["olusturma_tr"]) >= datetime.fromisoformat(
            day + "T" + card["saat"] + ":00+03:00"
        ):
            continue
        prior = {t["ad"]: t["p_birlesik10"] for t in card["atlar"]}
        if set(prior) != set(names) or not all(prior.values()):
            continue
        pa = np.array([prior[n] for n in names])
        pa /= pa.sum()
        mix = 0.8 * pa + 0.2 * ph
        for label, ps in [("10 dakika", pa), ("Arşiv · ortak", ph), ("Karma", mix)]:
            groups[label].append((r, ps))
        order = sorted(range(len(names)), key=lambda j: (-mix[j], names[j]))
        extra = max(order[3:], key=lambda j: surprise[sl][j], default=None)
        picks.append(
            [
                day,
                hip,
                no,
                names[w],
                odd,
                [names[j] for j in order[:4]],
                names[extra] if extra is not None else None,
            ]
        )
    lines = [
        "# Arşiv eğitimi · " + races[-1][0],
        "",
        f"{len(races)} koşu, {len(x)} start. Dışlanan koşu sayısı {sum(skip.values())}.",
        f"Doğrulama {races[a][0]} itibarıyla 180 yarış günü. Ayrı test {races[b][0]} itibarıyla 30 yarış günü.",
        f"{len(trials)} ayar denendi. En düşük doğrulama log kaybı {loss:.5f}. {leaves} yaprak, {it} tur, ölçek {scale}.",
        "",
        "|Model|Koşu|İlk 1|İlk 3|İlk 5|Sürpriz ilk 3|Log kayıp|",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for key, rows in groups.items():
        n, i, j, k, h, t, z = metrics(rows)
        lines.append(f"|{key}|{n}|{i}|{j}|{k}|{h}/{t}|{z}|")
    rare_picks = [q for q in picks if q[4] >= 10]
    lines += [
        "",
        "10 dakika ve karma yalnızca eşleşen yarışlarda karşılaştırılır. Karma %80 mevcut tahmin ve %20 arşiv olasılığıdır. Sürpriz eşiği kesin ganyan ≥10.",
    ]
    for label, items in [("Ortak koşu", picks), ("Sürpriz", rare_picks)]:
        lines.append(
            f"- {label} ({len(items)}) · Karma ilk dört {sum(q[3] in q[5] for q in items)}, ilk üç ve özel aday {sum(q[3] in q[5][:3] + [q[6]] for q in items)}."
        )
    lines += [
        "",
        "Son ağırlıklar testten sonra tüm verilerle yeniden eğitildi. Kısmi ölçümler yalnız sonraki günlerde kullanılır.",
    ]
    for label, target, l, t in [("arsiv", y, leaves, it), ("surpriz", rare, 15, 90)]:
        final = fit(x, target, len(x), l, t)
        path = out / (label + ".txt")
        final.save_model(str(path))
        restored = lgb.Booster(model_file=str(path))
        assert np.allclose(final.predict(x[-100:]), restored.predict(x[-100:]))
    meta = {
        "trained": datetime.now().astimezone().isoformat(),
        "commit": os.getenv("GITHUB_SHA"),
        "trials": trials,
        "scale": scale,
        "dates": [races[i][0] for i in (0, a, b, -1)],
        "counts": [a, b - a, len(races) - b],
        "excluded": skip,
        "comparison": picks,
    }
    (out / "ayar.json").write_text(
        json.dumps(meta, ensure_ascii=False, allow_nan=False)
    )
    report = "\n".join(lines) + "\n"
    (out / "rapor.md").write_text(report)
    if os.getenv("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as file:
            file.write(report)
    print(report)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
