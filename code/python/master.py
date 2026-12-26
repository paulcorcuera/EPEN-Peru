"""Ejecutar desde la raíz del repositorio con Python 3.11 o posterior."""
import argparse
from pathlib import Path
import subprocess
import sys

from epen import COUNTS, check, interviews, label, links, panel_fields, read_wave, supplement

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "output" / "python"


def save(table, name):
    dest = OUT / (name + ".csv")
    temp = dest.with_suffix(".part")
    table.to_csv(temp, index=False, chunksize=10000, lineterminator="\n")
    temp.replace(dest)
    print(f"{name}: {len(table):,} registros", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("first", nargs="?", type=int, default=2022)
    parser.add_argument("last", nargs="?", type=int, default=2026)
    parser.add_argument("--offline", action="store_true", help="Usar las bases ya extraídas")
    parser.add_argument("--no-imr", action="store_true", help="Omitir los anexos de subempleo")
    args = parser.parse_args()
    if not 2022 <= args.first <= args.last <= 2026:
        parser.error("Elija un intervalo entre 2022 y 2026.")
    if not args.offline:
        subprocess.run([sys.executable, "code/download/fetch.py", str(args.first), str(args.last)],
                       check=True, cwd=ROOT)
    OUT.mkdir(parents=True, exist_ok=True)
    previous = None
    for year in range(args.first, args.last + 1):
        addon = supplement(RAW, year) if year <= 2024 and not args.no_imr else None
        table = interviews(read_wave(RAW, year), year, addon)
        check(len(table) == COUNTS[year], f"{year}: cambió el número de entrevistas")
        save(table, "entrevistas_" + label(year))
        if year < 2026:
            current = panel_fields(table)
            if previous is not None:
                panel = links(previous, current)
                check(len(panel) > 0, "Panel vacío")
                save(panel, f"panel_{year-1}_{year}")
            previous = current
        del table
    if args.no_imr:
        print("Sin IMR. No usar para replicar las series de subempleo.")
    print("EPEN_OK")


if __name__ == "__main__":
    main()
