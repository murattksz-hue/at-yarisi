import unittest
from datetime import date, timedelta
from unittest.mock import patch

import numpy as np

from scripts import arsiv_egit as ae


class ArchiveTest(unittest.TestCase):
    def test_split(self):
        rows = [
            [(date(2021, 1, 1) + timedelta(days=i)).isoformat()]
            for i in range(365)
            for _ in range(2)
        ]
        self.assertEqual(ae.split(rows), (310, 670))

    def test_probability(self):
        p = ae.probability(np.arange(5), np.array([2, 3]), 0.9)
        np.testing.assert_allclose([sum(p[:2]), sum(p[2:])], [1, 1])

    def test_no_result_features(self):
        def data(reverse):
            rows = []
            for i in (1, 2):
                row = dict.fromkeys(
                    [
                        "jokey",
                        "antrenor",
                        "baba",
                        "sahip",
                        "yas",
                        "grup",
                        "pist",
                        "tur",
                        "taki",
                    ],
                    "A",
                )
                row.update(
                    hip="Adana",
                    tarih="2026-01-01",
                    kosu="1",
                    kod=str(i),
                    at=str(i),
                    start=str(i),
                    kilo="55",
                    hp="40",
                    mesafe="1200",
                    sonuc=str(3 - i if reverse else i),
                    ganyan="20" if reverse else "2",
                )
                rows.append(row)
            with patch.object(ae, "history", return_value=[("2026-01-01", rows)]):
                return ae.build()[0]

        np.testing.assert_array_equal(data(True), data(False))

class PartialHistoryTest(unittest.TestCase):
    def test_partial_and_cutoff(self):
        import json, tempfile
        from pathlib import Path
        from scripts.kismi22 import History, COLUMNS

        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            folder = root / 'video_analiz/analiz22'
            folder.mkdir(parents=True)
            for day, score in [('20260205', 0), ('20260206', 8)]:
                race = {'atlar': {'123': {'5': {'son_kazanc': score}}}}
                data = {'tam_analiz': False, 'kosular': {day+'_ADANA_1': race}}
                (folder / (day+'.json')).write_text(json.dumps(data))
            h = History(root)
            h.advance('2026-02-06')
            rows = [{'kod': '123'}, {'kod': '124'}]
            x = h.block(rows, date(2026, 2, 6).toordinal())
            self.assertEqual(list(x[:, 0]), [1, 0])
            self.assertTrue(np.isnan(x[1, 1:]).all())
            col = COLUMNS.index(('5', 'son_kazanc')) + 1
            self.assertEqual(x[0, col], 0)
            h.advance('2026-02-07')
            self.assertEqual(h.block(rows, date(2026, 2, 7).toordinal())[0, col], 4)
            with self.assertRaises(ValueError):
                h.block(rows, date(2026, 2, 6).toordinal())
