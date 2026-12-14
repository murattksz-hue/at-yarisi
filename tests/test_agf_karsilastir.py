import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


class AgfTest(unittest.TestCase):
    def test_karsilastirma(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            script = root / "scripts/agf_karsilastir.py"
            script.parent.mkdir()
            shutil.copy(Path(__file__).resolve().parents[1] / "scripts" / script.name, script)
            day = root / "veri/agf_kayit/2026-12-14"
            day.mkdir(parents=True)
            for tjk, eb, expected in [
                ([], [], (None, None, None)),
                ([60, 40], [], (None, None, None)),
                ([], [60, 40], (1, None, None)),
                ([60, 40], [60, 40], (1, True, None)),
                ([50, 30, 20], [50, 30, 20], (1, True, True)),
                ([50, 30, 20], [30, 50, 20], (1, False, False)),
            ]:
                with self.subTest(tjk=tjk, eb=eb):
                    rows = ["1. Kosu :"]
                    source = {}
                    for i in range(3):
                        name = f"At{i+1}"
                        agf = f"%{tjk[i]}(1)" if i < len(tjk) else ""
                        rows.append(f"{i+1};{name}" + ";" * 9 + agf)
                        source[name] = [eb[i] if i < len(eb) else None, None, None, False]
                    (day / "Bursa_1000UTC.csv").write_text("\n".join(rows))
                    (day / "Bursa_1000UTC_ebayi.json").write_text(json.dumps({"1": source}))
                    subprocess.run([sys.executable, script, day.name, "Bursa", "1"],
                                   check=True, capture_output=True)
                    data = json.loads((day / "karsilastirma.json").read_text())
                    a = data["Bursa-1"]["altililar"][0]
                    self.assertEqual((a["altili"], a["ayni_favori"], a["ilk3_ayni"]), expected)
                    cells = (day / "GUNLUK.md").read_text().split("| Bursa | 1 |")[1].split("|")
                    marks = {None: "—", True: "✓", False: "✗"}
                    self.assertEqual([c.strip() for c in cells[4:6]], [marks[v] for v in expected[1:]])
