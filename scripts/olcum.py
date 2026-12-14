"""Dondurulmuş tahminlerin güvenilirliği ve yarış sonrası tempo ölçümü."""

import csv
import math
import re
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from statistics import mean, median

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ogrenme as m

ROOT = m.V / "denetim"


def calibration(rows, arm):
    # Bir koşu bir gözlem. Yalnızca o modelin birinci tercihini ölç.
    pairs = []
    for r in rows:
        ps = r["p"].get(arm)
        if (
            not ps
            or len(ps) != len(r["rows"])
            or not all(math.isfinite(p) and 0 <= p <= 1 for p in ps)
            or abs(sum(ps) - 1) > 0.005
        ):
            continue
        i = ps.index(max(ps))
        pairs.append((ps[i], int(list(r["rows"])[i] == r["winner"])))
    if not pairs:
        return []
    bins = defaultdict(list)
    for p, y in pairs:
        bins[min(9, int(p * 10))].append((p, y))
    brier = mean((p - y) ** 2 for p, y in pairs)
    error = sum(abs(sum(p - y for p, y in b)) for b in bins.values()) / len(pairs)
    lines = [
        f"### {arm} · {len(pairs)} koşu",
        "",
        f"Brier {brier:.4f}, ağırlıklı mutlak kalibrasyon farkı {100*error:.2f} yüzde puan.",
        "",
        "|Tahmin aralığı|Koşu|Ortalama tahmin|Kazanan|İsabet|%95 Wilson aralığı|",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for i, b in sorted(bins.items()):
        n = len(b)
        wins = sum(y for p, y in b)
        p = wins / n
        z = 1.96
        scale = 1 + z * z / n
        middle = (p + z * z / (2 * n)) / scale
        radius = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / scale
        lines.append(
            f"|%{i*10}–{i*10+10}|{n}|%{100*mean(x for x,y in b):.1f}|{wins}|%{100*p:.1f}|%{100*(middle-radius):.1f}–{100*(middle+radius):.1f}|"
        )
    return lines + [""]


def reliability():
    results = m.outcomes()
    early, live = [], []
    for f in sorted((m.V / "tahminler_10dk").glob("????-??-??.json")):
        for key, r in m.read(f)["kosular"].items():
            t = m.start(f.stem, r)
            created = datetime.fromisoformat(r["olusturma_tr"])
            if not (0 < r["goruntu_koşuya_dk"] <= 20 and created < t):
                continue
            rows = {a["ad"]: a for a in r["atlar"]}
            p = {
                k: [a[col] for a in r["atlar"]]
                for k, col in [("A", "p_birlesik10"), ("P", "p_piyasa10")]
            }
            item = m.label(dict(day=f.stem, key=key, rows=rows, p=p), results)
            if item and not item.get("withdrawn"):
                early.append(item)
    for f in sorted((m.OUT / "canli").glob("????-??-??.json")):
        for key, r in m.read(f).items():
            if (
                r["day"] != f.stem
                or r["key"] != key
                or datetime.fromisoformat(r["created"])
                >= datetime.fromisoformat(r["start"])
            ):
                continue
            item = m.label(r, results)
            if item and not item.get("withdrawn"):
                live.append(item)
    lines = [
        "# Tahmin güvenilirliği",
        "",
        "Her koşuda modelin ilk seçiminin kazanma ihtimali ile gerçekleşen sonuç karşılaştırılır. Sonradan koşmayan at, eksik sonuç ve birden fazla birinci içeren kayıtlar dışarıda kalır. Düşük Brier daha iyidir.",
        "",
        "Aralıklar alt sınırı içerir. Son aralık %100'ü de kapsar. Az gözlemli dilimlerde belirsizlik yüksektir. Wilson aralıkları koşuların bağımsız olduğunu varsayar.",
        "",
        "## Yarış öncesi 10 dakika arşivi",
        "",
        "A mevcut birleşik model, P piyasa tahminidir.",
        "",
    ]
    for arm in ("A", "P"):
        lines.extend(calibration(early, arm))
    lines.extend(["## Son 5 dakika canlı kayıtları", ""])
    if live:
        for arm in ("aktif", "A", "B", "C", "D", "E", "S", "P", "son_piyasa"):
            lines.extend(calibration(live, arm))
    else:
        lines.append("Henüz puanlanabilir canlı tahmin yok.")
    (ROOT / "GUVEN.md").write_text("\n".join(lines).rstrip() + "\n")


def seconds(value):
    match = re.fullmatch(r"(\d+)[.:]([0-5]\d)\.(\d\d)", value.strip())
    if not match:
        raise ValueError(value)
    mins, secs, cs = map(int, match.groups())
    return 60 * mins + secs + cs / 100


def splits(points, distance):
    # Yetkili zaman çizelgesinde ölçüm yoksa ara değer uydurma.
    if distance not in points or distance <= 800:
        raise ValueError("Bitiş veya mesafe geçersiz")
    last = 0
    for at, (time, rank) in sorted(points.items()):
        if (
            at <= 0
            or at > distance
            or not math.isfinite(time)
            or time <= last
            or rank < 1
        ):
            raise ValueError("Geçersiz geçiş")
        last = time
    values = {
        str(n): round(last - points[distance - n][0], 3)
        for n in (400, 600, 800)
        if distance - n in points
    }
    if 400 in points:
        gain = points[400][1] - points[distance][1]
        values["yer_kazanimi"] = gain
        values["stil"] = (
            "önde"
            if points[400][1] == 1
            else "geriden yükseldi" if gain >= 2 else "diğer"
        )
    return values


def horse_table():
    data = defaultdict(dict)
    for f in sorted((ROOT / "gecis").glob("*.csv")):
        with f.open(encoding="utf-8-sig") as handle:
            for a in csv.DictReader(handle):
                key = (a["tarih"], a["hip"], a["kosu"], a["at"], int(a["mesafe"]))
                at = int(a["metre"])
                if at in data[key]:
                    raise ValueError("Yinelenen ara derece")
                data[key][at] = (float(a["saniye"]), int(a["sira"]))
    return [(key, splits(points, key[-1])) for key, points in sorted(data.items())]


def tempo():
    groups = defaultdict(list)
    for f in sorted((ROOT / "tempo").glob("????-??-??.json")):
        for key, r in m.read(f).items():
            try:
                times = [seconds(t) for t in r["SON800"].split("-")]
                if not all(0 < t < 180 for t in times):
                    raise ValueError
                group = (r["PISTADI_TR"], int(r["MESAFE"]))
            except (ValueError, TypeError, KeyError):
                print(f"::warning::Geçersiz son 800 {f.stem} {key}")
                continue
            groups[group].append((min(times), max(times)))
    lines = [
        "# Tempo ve ara derece",
        "",
        f"eBayi sonuçlarından {sum(map(len,groups.values()))} koşunun son 800 metre ölçümü. Süreler saniye cinsindendir. Kaynak iki değer verdiğinde alt ve üst sınırlar ayrı özetlenir. Tek değerde iki sınır aynıdır.",
        "",
        "Bu ölçümler koşuya aittir. Tek bir ata veya kazanana atanmaz. Aynı yarışın tahminine aktarılmaz.",
        "",
        "|Pist|Mesafe|Koşu|Alt sınır medyanı|Üst sınır medyanı|",
        "|---|---:|---:|---:|---:|",
    ]
    for (surface, dist), values in sorted(groups.items()):
        lo, hi = zip(*values)
        lines.append(
            f"|{surface}|{dist}|{len(values)}|{median(lo):.2f}|{median(hi):.2f}|"
        )
    lines.extend(["", "## At bazında geçişler", ""])
    horses = horse_table()
    if not horses:
        lines.append(
            "At bazında izinli geçiş dosyası bulunmadığı için koşu stili hesaplanmadı."
        )
    for (day, hip, no, name, dist), row in horses:
        times = ", ".join(
            f"son {n} m {row[n]} s" for n in ("400", "600", "800") if n in row
        )
        lines.append(
            f"- {day} {hip} {no} {name} · {row.get('stil','belirsiz')} · {times}"
        )
    (ROOT / "TEMPO.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    ROOT.mkdir(exist_ok=True, parents=True)
    reliability()
    tempo()
