import json
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import baglanti_kontrol as b
import olcum as o


def test_sources(tmp_path):
    (tmp_path / "Adana_0530UTC.csv").write_text("1. Kosu : 15.00\nAt No;")
    with pytest.raises(ValueError):
        b.check(tmp_path)
    (tmp_path / "Adana_0530UTC_ebayi.json").write_text('{"1":{"X":[]}}')
    assert b.check(tmp_path) == {"Adana": 1}


def test_calibration():
    rows = [
        {"p": {"A": [0.7, 0.3]}, "rows": {"X": {}, "Y": {}}, "winner": a} for a in "XY"
    ]
    text = "\n".join(o.calibration(rows, "A"))
    assert "0.2900" in text and "20.00 yüzde puan" in text
    assert "|%70–80|2|%70.0|1|%50.0|" in text


def test_timing():
    assert o.seconds("0.49.35") == 49.35
    with pytest.raises(ValueError):
        o.seconds("0.69.33")
    splits = o.splits({400: (25, 5), 800: (50, 4), 1200: (75, 2)}, 1200)
    assert splits == {
        "400": 25,
        "800": 50,
        "yer_kazanimi": 3,
        "stil": "geriden yükseldi",
    }
    with pytest.raises(ValueError):
        o.splits({400: (25, 2), 1200: (24, 1)}, 1200)


def test_failed_job_retries(tmp_path):
    scripts = tmp_path / "scripts"
    scripts.mkdir()
    for name in ("agf_plan.py", "agf_tam.py"):
        shutil.copy(o.m.ROOT / "scripts" / name, scripts)
    plan = tmp_path / "veri/plan/2026-12-14.json"
    task = "Bursa 1. koşu -1dk kayıt"
    o.m.write(
        plan,
        {
            "kosular": {"Bursa": {"1": "14:00"}},
            "yapilan": [
                "12:00 kontrol",
                "Bursa 1. koşu son dakika özeti",
                "Bursa 1. koşu öğrenme",
                "Bursa 1. koşu -60dk kayıt",
            ],
            "son_sabah": 839,
        },
    )

    def run():
        subprocess.run(
            [sys.executable, "-I", scripts / "agf_plan.py"],
            check=True,
            env={"PLAN_SIMDI": "2026-12-14T13:59"},
        )
        return json.loads(plan.read_text())

    stub = scripts / "agf_kayit.py"
    stub.write_text("raise SystemExit(1)")
    failed = run()
    assert task not in failed["yapilan"] and failed["hatalar"][task]["deneme"] == 1
    stub.write_text("raise SystemExit(0)")
    ok = run()
    assert task in ok["yapilan"] and not ok["hatalar"]
