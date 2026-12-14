"""Üretim dosyalarına yazmadan iki program kaynağını doğrula."""

import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path


def check(folder):
    eb = {}
    tjk = {}
    for p in folder.glob("*_????UTC_ebayi.json"):
        data = json.loads(p.read_text())
        if data and all(isinstance(a, dict) and a for a in data.values()):
            eb[p.name.split("_")[0]] = set(data)
    for p in folder.glob("*_????UTC.csv"):
        text = p.read_text(encoding="utf-8-sig")
        numbers = set(re.findall(r"^(\d+)\. Kosu", text, re.M))
        if numbers and "At No;" in text:
            tjk[p.name.split("_")[0]] = numbers
    if not eb or eb != tjk:
        raise ValueError(f"Programlar eksik veya farklı. eBayi {eb}, TJK {tjk}")
    return {k: len(v) for k, v in eb.items()}


def main():
    day = datetime.now(timezone(timedelta(hours=3))).date()
    for attempt in range(2):
        with tempfile.TemporaryDirectory() as folder:
            dest = Path(folder) / "scripts"
            dest.mkdir()
            for name in ("agf_tam.py", "agf_kayit.py"):
                shutil.copy(Path(__file__).with_name(name), dest)
            try:
                subprocess.run(
                    [
                        sys.executable,
                        "-I",
                        dest / "agf_kayit.py",
                        day.strftime("%d.%m.%Y"),
                    ],
                    check=True,
                    timeout=150,
                )
                print(day, check(Path(folder) / "veri/agf_kayit" / day.isoformat()))
                return
            except (OSError, ValueError, subprocess.SubprocessError) as exc:
                print(f"::warning::Bağlantı denemesi {attempt+1} başarısız. {exc}")
                if attempt:
                    raise
                time.sleep(3)


if __name__ == "__main__":
    main()
