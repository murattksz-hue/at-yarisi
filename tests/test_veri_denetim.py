import sys
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import veri_denetim as d
import ogrenme as m


def test_status_and_freeze():
    raw = {
        "hava": {"HIPODROMYERI": "Bursa"},
        "kosular": [
            {
                "NO": 1,
                "TARIH": "14/12/2026",
                "atlar": [
                    {"AD": "X", "SONUC": 1, "GANYAN": "2,75"},
                    {"AD": "Y", "DERECE": "Derecesiz"},
                    {"AD": "Z", "KOSMAZ": True},
                ],
            }
        ],
    }
    result = d.results("2026-12-14", "Bursa", raw)
    original = dict(
        day="day",
        key="Bursa|1",
        rows={"X": {}, "Y": {}, "Z": {}},
        p={"A": [0.3, 0.2, 0.5]},
    )
    row = m.label(original, {("day", "Bursa|1"): result["Bursa|1"]})
    assert row["winner"] == "X" and row["payout"] == 2.75
    assert list(row["rows"]) == ["X", "Y"]
    assert row["p"]["A"] == pytest.approx([0.6, 0.4])
    assert len(original["rows"]) == 3 and original["p"]["A"][2] == 0.5
    with pytest.raises(ValueError):
        d.results("2026-12-13", "Bursa", raw)
    with pytest.raises(ValueError):
        d.results("2026-12-14", "Adana", raw)
    raw["kosular"][0]["atlar"][1].pop("DERECE")
    assert not d.results("2026-12-14", "Bursa", raw)


def test_conflict(tmp_path, monkeypatch):
    monkeypatch.setattr(m, "V", tmp_path)
    (tmp_path / "para_takip.csv").write_text(
        "tarih,hip,kosu,at,sonuc,kesin\n2026-12-14,Bursa,1,X,1,2\n"
    )
    m.write(
        tmp_path / "denetim/sonuc/2026-12-14.json",
        {"Bursa|1": {"X": [2, 2], "Y": [1, 3]}},
    )
    assert not m.outcomes()["2026-12-14", "Bursa|1"]


def test_country_suffix():
    rows = {"CHASE HORIZON (FR)": {"hp": 34}}
    assert m.horse_record(rows, "CHASE HORIZON")["hp"] == 34
    rows["CHASE HORIZON (USA)"] = {"hp": 43}
    assert not m.horse_record(rows, "CHASE HORIZON")


def test_dead_heat():
    r = dict(day="d", key="k", rows={"X": {}, "Y": {}})
    assert m.label(r, {("d", "k"): {"X": [1, 2], "Y": [1, 3]}}) is None


def test_only_prior_splits():
    from datetime import date
    workouts = [
        dict(tarih=f"{day}.12.2026", tur="Galop", puan=99, split={"400": seconds})
        for day, seconds in [(12, 25.3), (14, 23), (15, 22), (13, 24.1)]
    ]
    assert m.timed_workouts(workouts, date(2026,12,14)) == [24.1,25.3]
