"""Yarış sonuçlarını ve idmanları tamamla. Canlı tahmin dosyalarına yazmaz."""

import argparse
import json
import subprocess
import sys
import unicodedata
from collections import Counter
from datetime import date, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ogrenme as m

ROOT = m.V / "denetim"


def code(hip):
    return (
        unicodedata.normalize("NFKD", hip.replace("ı", "i"))
        .encode("ascii", "ignore")
        .decode()
        .upper()
    )


def results(day, hip, source):
    if source.get("hava", {}).get("HIPODROMYERI") != hip:
        raise ValueError("Hipodrom uyuşmuyor")
    out = {}
    for race in source["kosular"]:
        if race["TARIH"] != date.fromisoformat(day).strftime("%d/%m/%Y"):
            raise ValueError("Tarih uyuşmuyor")
        names = {}
        for a in race.get("atlar", []):
            if a["AD"] in names:
                raise ValueError("Çift at kaydı")
            if a.get("KOSMAZ") is True:
                status = "Koşmaz"
            elif str(a.get("SONUC")).isdigit() and int(a["SONUC"]) > 0:
                status = int(a["SONUC"])
            elif a.get("DERECE") == "Derecesiz":
                status = "Derecesiz"
            else:
                break
            names[a["AD"]] = [status, m.num(a.get("GANYAN"))]
        else:
            if any(x[0] == 1 for x in names.values()):
                out[f"{hip}|{race['NO']}"] = names
    return out


def update(day, races, cache=None):
    path = ROOT / "sonuc" / f"{day}.json"
    tempo_path = ROOT / "tempo" / path.name
    tempo = m.read(tempo_path)
    data = m.read(path)
    for hip in sorted({r["hip"] for r in races.values()}):
        url = f"https://ebayi.org/s/d/sonuclar/{day.replace('-','')}/full/{code(hip)}.json"
        try:
            raw = (
                (cache / f"{day}_{hip}.json").read_bytes()
                if cache
                else subprocess.check_output(
                    ["curl", "-fsS", "--max-time", "25", "-A", "Mozilla/5.0", url]
                )
            )
            source = json.loads(raw)
            parsed = results(day, hip, source)
            for race in source["kosular"]:
                key = f"{hip}|{race['NO']}"
                if key in races and key in parsed and race.get("SON800"):
                    tempo[key] = {k:race.get(k) for k in ("SON800","MESAFE","PISTADI_TR")}
            for key, names in parsed.items():
                if key in races:
                    data[key] = names
        except (
            OSError,
            ValueError,
            KeyError,
            TypeError,
            subprocess.CalledProcessError,
        ) as exc:
            print(f"::warning::{day} {hip} sonuç kontrolü başarısız {exc}")
    if tempo:
        m.write(tempo_path, tempo)
    if data:
        m.write(path, data)


def workouts(day, races, cache=None):
    for hip in sorted({r["hip"] for r in races.values()}):
        path = m.V / "galop" / f"{day}_{hip}.json"
        data = m.read(path)
        subset = {
            str(r["kosu"]): {a["ad"] for a in r["atlar"]}
            for r in races.values()
            if r["hip"] == hip
        }
        missing = [n for n, names in subset.items() if names.difference(data)]
        if not missing:
            continue
        with TemporaryDirectory() as tmp:
            dest = Path(tmp) / "galop.json"
            args = [
                sys.executable,
                "-I",
                str(Path(__file__).with_name("galop_pegadrom.py")),
                day,
                hip,
                str(max(map(int, subset))),
                str(dest),
                ",".join(missing),
            ]
            if cache:
                args.append(str(cache))
            try:
                subprocess.run(args, check=True, timeout=150)
            except subprocess.SubprocessError as exc:
                print(f"::warning::{day} {hip} galop alınamadı {exc}")
                continue
            for name, row in m.read(dest).items():
                if name not in subset.get(str(row["kosu"]), set()):
                    continue
                items = [
                    b
                    for b in row["idmanlar"]
                    if m.datetime.strptime(b["tarih"], "%d.%m.%Y").date().isoformat()
                    < day
                ]
                if items:
                    for b in items:
                        b.pop("puan",None)
                    data.setdefault(name, dict(kosu=row["kosu"], idmanlar=items))
        if data:
            m.write(path, data)


def audit(files, title):
    base = m.outcomes(extra=False)
    actual = m.outcomes()
    counts = Counter()
    missing = Counter()
    details = []
    checks = []
    prices = []
    timing = Counter()
    for f in files:
        races = m.read(f).get("kosular", {})
        plan = m.read(m.V / "plan" / f.name).get("kosular", {})
        for hip, times in plan.items():
            for no in times:
                if f"{hip}|{no}" not in races:
                    details.append(f"- {f.stem} {hip} {no} tahmin yok")
                    counts["unplanned"] += 1
        for key, race in races.items():
            counts["total"] += 1
            # Bu ölçümler yalnızca rapora gider. Son dakikaları tahmine aktarma.
            for path in (m.V / "agf_kayit" / f.stem).glob(
                f"{race['hip']}_????UTC_ebayi.json"
            ):
                hm = path.name.rsplit("_", 2)[1][:4]
                if not hm.isdigit():
                    continue
                dt = m.datetime.strptime(f.stem + hm, "%Y-%m-%d%H%M").replace(
                    tzinfo=m.timezone.utc
                )
                minutes = int((m.start(f.stem, race) - dt).total_seconds() / 60)
                if minutes in (120, 90, 60, 45, 30, 20, 15, 10, 5, 3, 1) and m.read(
                    path
                ).get(str(race["kosu"])):
                    timing[minutes] += 1
            start = m.start(f.stem, race)
            r = m.features(f.stem, race, start - timedelta(minutes=4))
            desc = f"{f.stem} {key.replace('|',' ')}"
            if not r:
                details.append(f"- {desc} geç veya eski tahmin")
                continue
            old = m.label(r, base)
            item = m.label(r, actual)
            if old:
                counts["before"] += 1
            if not item:
                finish = actual.get((f.stem, key), {})
                n = sum(x[0] == 1 for x in finish.values())
                reason = (
                    "birden fazla kazanan"
                    if n > 1
                    else (
                        "sonuç yok veya çelişkili"
                        if not finish
                        else "at listesi veya kazanan uyuşmuyor"
                    )
                )
                details.append(f"- {desc} {reason}")
                continue
            counts["after"] += 1
            for name, (_, previous) in base.get((f.stem, key), {}).items():
                updated = item["finish"][name][1]
                if previous and updated and previous != updated:
                    prices.append(f"- {desc} {name} {previous} → {updated}")
            if not old:
                diff = set(r["rows"]) - set(base.get((f.stem, key), {}))
                why = Counter(
                    (
                        str(item["finish"][x][0])
                        if isinstance(item["finish"][x][0], str)
                        else "sıra"
                    )
                    for x in diff
                )
                checks.append(
                    f"- {desc} " + ", ".join(f"{k} {v}" for k, v in sorted(why.items()))
                )
            if not item["payout"]:
                counts["payout"] += 1
            rows = list(r["rows"].values())
            counts["horses"] += len(rows)
            for x in rows:
                for k in [
                    "galop_400",
                    "kilo",
                    "jokey",
                    "hp",
                    "pist_oran",
                    "mesafe",
                    "jokey_degisti",
                    "ort_sira_8",
                ]:
                    if x.get(k) is None:
                        missing[k] += 1
            for w in m.WINDOWS:
                counts[w] += int(any(x.get(f"g{w}") is not None for x in rows))
    lines = [
        f"# Veri denetimi · {title}",
        "",
        f"Planlı olup tahmini eksik {counts['unplanned']}. Kayıtlı tahmin {counts['total']}.",
        f"İlk sonuç dosyasıyla eşleşen {counts['before']}, doğrulama sonrası {counts['after']}.",
        f"Kazanan ganyanı eksik {counts['payout']}.",
        "",
        "## Eksik at kayıtları",
        "",
        f"Toplam {counts['horses']} at kaydı. İlk start gibi doğal eksikler dahildir.",
        "",
    ]
    lines += [
        f"- {k} {missing[k]}"
        for k in [
            "galop_400",
            "kilo",
            "jokey",
            "hp",
            "pist_oran",
            "mesafe",
            "jokey_degisti",
            "ort_sira_8",
        ]
    ]
    lines += [
        "",
        "## Ganyan görüntüsü olan koşular",
        "",
        "Arşiv provası başlangıçtan 4 dakika önce kesilir. 3 ve 1 dakika sonradan incelenir.",
        "",
    ]
    lines += [f"- {w} dakika {counts[w]}" for w in m.WINDOWS]
    lines += [
        "",
        "## Tam dakikada eBayi kaydı",
        "",
        "Tüm tahminler için toleranssız sayım. Koşu kaydı bulunması her atın oranının dolu olduğunu garanti etmez.",
        "",
    ]
    lines += [
        f"- {w} dakika {timing[w]}" for w in (120, 90, 60, 45, 30, 20, 15, 10, 5, 3, 1)
    ]
    lines += (
        ["", "## Dışarıda kalanlar", ""]
        + (details or ["Yok."])
        + ["", "## Tamamlanan koşular", ""]
        + (checks or ["Yok."])
    )
    lines += ["", "## Ganyan farkları (ilk kayıt → eBayi sonuç arşivi)", ""] + (
        prices or ["Yok."]
    )
    ROOT.mkdir(parents=True, exist_ok=True)
    (ROOT / f"{title}.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("day", help="YYYY-AA-GG veya arsiv")
    p.add_argument("--sonuc", action="store_true")
    p.add_argument("--galop", action="store_true")
    p.add_argument("--cache", type=Path)
    args = p.parse_args()
    d = m.V / "tahminler_10dk"
    files = (
        sorted(d.glob("????-??-??.json"))
        if args.day == "arsiv"
        else [d / (date.fromisoformat(args.day).isoformat() + ".json")]
    )
    for f in files:
        races = m.read(f).get("kosular", {})
        if args.sonuc:
            update(f.stem, races, args.cache)
        if args.galop:
            workouts(f.stem, races, args.cache)
    audit(files, args.day)
