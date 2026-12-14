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


def test_temperature():
    raw = [0.7, 0.2, 0.1, 0]
    calibrated = o.m.temperature(raw, 0.85)
    assert sum(calibrated) == pytest.approx(1)
    assert calibrated == sorted(calibrated, reverse=True)
    assert calibrated[0] < raw[0] and calibrated[-1] == 0
    with pytest.raises(ValueError):
        o.m.temperature([0, 0], 0.85)


def test_future_and_shadow():
    raw = [0.8, 0.2]
    p = {"A": raw, "aktif": raw}
    state = {"power": 0.85, "through": "2026-12-14", "enabled": False}
    assert o.m.apply_calibration(p, "2026-12-14", state) == {}
    assert "A_kalibre" not in p
    o.m.apply_calibration(p, "2026-12-15", state)
    assert p["aktif"] == raw and p["A_kalibre"] != raw
    o.m.apply_calibration(p, "2026-12-16", dict(state, enabled=True))
    assert p["aktif"] == p["A_kalibre"] and p["A"] == raw


def test_paired_gate():
    state = {"power": 0.85, "cutoff": "2026-12-14", "historical_ok": True}
    rows = [
        dict(
            day=f"2026-12-{15+i%4}",
            calibration=state,
            rows={"a": {}, "b": {}},
            p={"A": [0.8, 0.2], "A_kalibre": [0.76, 0.24]},
            winner="b",
        )
        for i in range(50)
    ]
    assert not o.validate_live(rows[:-1], state)[1]
    assert not o.validate_live([dict(r, day="2026-12-15") for r in rows], state)[1]
    assert not o.validate_live(rows, dict(state, historical_ok=False))[1]
    assert not o.validate_live(rows, dict(state, power=0.9))[1]
    assert o.validate_live(rows, state)[1]
    assert not o.validate_live([dict(r, winner="a") for r in rows], state)[1]
