"""Pruebas pequeñas sin datos personales ni acceso a internet."""
from pathlib import Path
import sys
import unittest

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "code/python"))
from epen import KEY, attach_imr, links, panel_fields


class Interviews(unittest.TestCase):
    def test_imr(self):
        data = pd.DataFrame([[2024, 2, "00001", 1, "0004", 1, 1],
                             [2024, 2, "00001", 1, "0004", 1, 2]], columns=KEY)
        data = data.assign(ocup300=[1, 3], whorat=26, c333=1, c334=1,
                           subempleo=float("nan"), imr=float("nan"))
        addon = data.loc[[0], KEY].astype(int).assign(imr=999, subempleo=1)
        attach_imr(data, addon, 2024)
        self.assertEqual(data.loc[0, "imr"], 999)
        self.assertTrue(pd.isna(data.loc[1, "subempleo"]))
        self.assertEqual(data.loc[0, "selviv"], "0004")
        with self.assertRaises(pd.errors.MergeError):
            attach_imr(data, pd.concat([addon, addon]), 2024)
        with self.assertRaisesRegex(ValueError, "sin IMR"):
            attach_imr(data, addon.assign(c201=3), 2024)

    def test_first_visit_and_identity(self):
        def wave(year, rows):
            d = pd.DataFrame(rows, columns=["llave_panel", "mes", "c301_dia"])
            return panel_fields(d.assign(trimestre=(d.mes - 1) // 3 + 1, anio=year,
                                         c301_mes=1, c301_anio=1994, sexo=1, edad=year-1994,
                                         peso=8, estado=2))
        a = wave(2024, [("01", 1, 3), ("02", 1, 5), ("02", 4, 5),
                        ("03", 1, 7), ("03", 4, 8), ("04", 1, None)])
        b = wave(2025, [("01", 1, 3), ("02", 4, 5), ("03", 1, 7), ("04", 1, None)])
        self.assertEqual(links(a, b).llave_panel.tolist(), ["01"])


if __name__ == "__main__":
    unittest.main()
