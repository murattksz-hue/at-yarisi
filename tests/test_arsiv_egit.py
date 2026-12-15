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
