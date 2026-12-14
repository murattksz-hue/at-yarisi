import sys
from datetime import datetime
from pathlib import Path
import shutil
import subprocess
import os
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import ogrenme as o


def test_snapshot_cutoff(tmp_path, monkeypatch):
    monkeypatch.setattr(o, "V", tmp_path)
    day = "2026-12-14"
    for hm in ["1045", "1050", "1055", "1057", "1100", "1101"]:
        o.write(
            tmp_path / "agf_kayit" / day / f"Bursa_{hm}UTC_ebayi.json", {"1": {"A": hm}}
        )
    snaps = o.snapshots(
        day,
        {"hip": "Bursa", "kosu": 1, "saat": "14:00"},
        datetime.fromisoformat(day + "T13:55:20+03:00"),
    )
    assert list(snaps) == [15, 10, 5]
    assert snaps[5] == (5, {"A": "1055"})


def test_missing_and_movement():
    assert o.movement("A", {})["agf5"] is None
    snaps = {
        60: (60, {"A": [10, None, "5,0", False], "B": [90, None, 2, False]}),
        5: (5, {"A": [60, None, 3, False], "B": [40, None, 4, False]}),
    }
    x = o.movement("A", snaps)
    assert x["g_dusus"] == pytest.approx(0.4)
    assert x["favori_degisti"] == 1
    assert x["agf_artis"] == 0.5


def test_promotion():
    rows = []
    for i in range(56):
        p = {k: [0.4, 0.6] for k in ["A", "P", "son_piyasa", "aktif"]}
        p.update(B=[0.7, 0.3], C=[0.2, 0.8])
        rows.append(dict(day=str(i // 14), rows={"x": {}, "y": {}}, winner="x", p=p))
    assert not o.decision(rows, [])
    assert not o.decision(rows[:49], ["B"])
    assert not o.decision(rows, ["C"])
    assert o.decision(rows, ["B", "C"]) == "B"
    for r in rows:
        r["p"]["aktif"] = [0.9, 0.1]
    assert not o.decision(rows, ["B"])


def test_exclude_invalid_results():
    r = dict(day="d", key="k", rows={"a": {}, "b": {}})
    for results in [{"a": (1, 2)}, {"a": (1, 2), "b": (1, 2)}]:
        assert not o.label(r, {("d", "k"): results})


def test_plan(tmp_path):
    scripts = tmp_path / "scripts"
    scripts.mkdir()
    for s in ("agf_plan.py", "agf_tam.py"):
        shutil.copy(o.ROOT / "scripts" / s, scripts)
    day = "2026-12-14"
    o.write(
        tmp_path / "veri" / "plan" / (day + ".json"),
        dict(kosular={"Bursa": {"1": "14:00"}}, yapilan=[]),
    )

    def run(hm):
        return subprocess.check_output(
            [sys.executable, "-I", scripts / "agf_plan.py"],
            env=dict(os.environ, PLAN_SIMDI=day + "T" + hm, PLAN_DENEME="1"),
            text=True,
        )

    assert "-120dk kayıt" in run("12:00")
    assert "-90dk kayıt" in run("12:30")
    assert "-45dk kayıt" in run("13:15")
    assert "-20dk kayıt" in run("13:40")
    assert "-15dk kayıt" in run("13:45")
    assert "ogrenme.py canli 2026-12-14 Bursa|1" in run("13:55")
    assert "ogrenme.py canli" not in run("13:56")
    assert "-1dk kayıt" in run("13:59")
    assert "ogrenme.py rapor" in run("14:15")


def test_real_replay(tmp_path, monkeypatch):
    pytest.importorskip("lightgbm")
    pytest.importorskip("catboost")
    day = "2026-12-14"

    class Clock(datetime):
        now_at = "13:55:15"

        @classmethod
        def now(cls, tz):
            return cls.fromisoformat(day + "T" + cls.now_at + "+03:00")

    monkeypatch.setattr(o, "datetime", Clock)
    monkeypatch.setattr(o, "OUT", tmp_path)
    # Tarihsel prova. Yalnızca daha eski günlerle eğitilmiş test modeli.
    samples = o.archive("2026-12-10")
    models = o.fit(samples)
    monkeypatch.setattr(o, "load_models", lambda v: models)
    o.write(
        tmp_path / "surum" / "2026-12-10" / "model.json",
        dict(weights={"A": 0.5, "C": 0.5}),
    )
    o.live(day, "Bursa|1")
    path = tmp_path / "canli" / (day + ".json")
    raw = path.read_bytes()
    r = o.read(path)["Bursa|1"]
    assert "winner" not in r
    assert all(sum(v) == pytest.approx(1) for v in r["p"].values())
    assert r["p"]["aktif"] == r["p"]["A"]
    Clock.now_at = "13:56:00"
    o.live(day, "Bursa|1")
    assert path.read_bytes() == raw
    Clock.now_at = "14:30:00"
    o.live(day, "Bursa|2")
    assert path.read_bytes() == raw
    o.nightly(day)
    assert "puanlanan 1." in (tmp_path / "karne" / (day + ".md")).read_text()
