"""Cotejo integral de una edición ya construida por ambos caminos."""
import argparse
from pathlib import Path
import warnings

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = {
    "entrevistas_2022": 303987, "entrevistas_2023": 303988,
    "entrevistas_2024": 299929, "entrevistas_2025": 297341,
    "entrevistas_2026T2": 76362, "panel_2022_2023": 64782,
    "panel_2023_2024": 65228, "panel_2024_2025": 63284,
}
TEXT = {"llave_panel": str, "conglomerado": str, "selviv": str, "codciudad": str, "nomciudad": str}


def compare(name, expected, imr):
    stata = ROOT / "output/stata" / (name + ".dta")
    python = ROOT / "output/python" / (name + ".csv")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UnicodeWarning)
        a = pd.read_stata(stata, convert_categoricals=False, convert_dates=False)
    b = pd.read_csv(python, dtype=TEXT, float_precision="round_trip", low_memory=False)
    if len(a) != expected or len(b) != expected or set(a) != set(b):
        raise ValueError(f"{name}: revisar filas y columnas")
    if name.startswith("entrevistas_") and int(name[12:16]) <= 2024 and imr:
        if not a.imr.notna().equals(a.activo.eq(1)) or not a.subempleo.notna().equals(a.activo.eq(1)):
            raise ValueError(f"{name}: falta el anexo completo de subempleo")
    different = []
    for field in a:
        if field in TEXT:
            ok = a[field].fillna("").eq(b[field].fillna("")).all()
        else:
            x, y = a[field].to_numpy(float), b[field].to_numpy(float)
            if field in ("ano", "anio", "mes", "muestra", "hogar", "c201", "estado",
                         "subempleo", "estrato", "he_upm", "he_estrato", "ccdd"):
                ok = np.array_equal(x, y, equal_nan=True)
            else:
                ok = np.allclose(x, y, atol=1e-12, rtol=1e-12, equal_nan=True)
        if not ok:
            different.append(field)
    if different:
        raise ValueError(f"{name}: revisar {', '.join(different)}")
    print(f"{name}: {expected} registros y {len(a.columns)} columnas coinciden", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--no-imr", action="store_true")
    args = parser.parse_args()
    for name, n in EXPECTED.items():
        compare(name, n, not args.no_imr)
