"""Armar entrevistas y enlaces a doce meses. No calcula indicadores de Yarpuy."""
from pathlib import Path
import warnings

import numpy as np
import pandas as pd


KEY = "anio mes conglomerado muestra selviv hogar c201".split()
PANEL = ["llave_panel", "trimestre"]
TEXT = ["conglomerado", "selviv", "llave_panel"]
FIELDS = ("ccdd area resident c207 c208 c301_mes c301_dia c301_anio c310 ocup300 "
          "informal_p estrato ingtotp ingtrabw whorat c318_t c328_t c333 c334 "
          "c309_cod c308_cod c317 c317a c366 c366_1 c366_2 c312 "
          "i345_1 i348 d347_t d350").split()
FIELDS += [f"c{q}_{i}" for q in [364, 365] for i in range(1, 5)]
COUNTS = {2022: 303987, 2023: 303988, 2024: 299929, 2025: 297341, 2026: 76362}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def label(year):
    return "2026T2" if year == 2026 else str(year)


def read_wave(raw: Path, year: int):
    folder = raw / label(year)
    matches = list(folder.rglob("*.csv" if year == 2022 else "*.dta"))
    check(len(matches) == 1, f"Se requiere una sola base en {folder}")
    if year == 2022:
        # La edición de 2022 ofrece CSV. No convertir los códigos a números.
        types = {col.upper(): str for col in TEXT}
        data = pd.read_csv(matches[0], dtype=types, low_memory=False,
                           encoding="latin1", float_precision="round_trip")
    else:
        with warnings.catch_warnings():
            # Algunas etiquetas de variables antiguas usan otra codificación.
            warnings.simplefilter("ignore", UnicodeWarning)
            data = pd.read_stata(matches[0], convert_categoricals=False, convert_dates=False)
    data.columns = data.columns.str.lower()
    check(data.columns.is_unique, f"{year}: nombres repetidos")
    return data


def supplement(raw, year):
    file = raw / f"imr_{year}.csv"
    if not file.is_file():
        raise FileNotFoundError(f"Falta {file}. Ver README para solicitar el anexo al INEI.")
    d = pd.read_csv(file, na_values=[" "], low_memory=False, float_precision="round_trip")
    d.columns = d.columns.str.lower()
    d.rename(columns={f"imr_{year}": "imr"}, inplace=True)
    return d[KEY + ["imr", "subempleo"]]


def numeric_keys(data):
    keys = data[KEY].apply(pd.to_numeric)
    check(keys.notna().all().all() and (keys % 1 == 0).all().all(), "Llave incompleta o no entera")
    return keys.astype("int64")


def attach_imr(data, addon, year):
    # Al normalizar las llaves, las filas ajenas a la PEA pueden coincidir.
    addon = addon.loc[addon.subempleo.notna()].reset_index(drop=True)
    ref = numeric_keys(addon)
    ref[["imr", "subempleo"]] = addon[["imr", "subempleo"]].apply(pd.to_numeric)
    check(ref.anio.eq(year).all() and ref.subempleo.isin([1, 2, 3, 4]).all()
          and ref.imr.dropna().gt(0).all(), f"{year}: revisar el anexo de subempleo")
    active = data.ocup300.isin([1, 2])
    joined = numeric_keys(data.loc[active]).merge(ref, on=KEY, how="left", validate="one_to_one")
    check(joined.imr.gt(0).all(), f"{year}: hay personas activas sin IMR")
    data.loc[active, ["imr", "subempleo"]] = joined[["imr", "subempleo"]].to_numpy()
    check(data.subempleo.eq(4).equals(data.ocup300.eq(2)) and
          data.subempleo.isin([1, 2, 3]).equals(data.ocup300.eq(1)),
          f"{year}: la condición de actividad no coincide con el anexo")
    visible = data.subempleo.eq(1)
    check((data.whorat.lt(35) & data.c333.eq(1) & data.c334.eq(1))[visible].all(),
          f"{year}: clasificación de horas incompatible")


def interviews(data, year, addon=None):
    weight = "fac_t300" if year == 2026 else "fac300_anual"
    required = set(KEY + TEXT + FIELDS + [weight])
    check(required <= set(data), f"{year}: faltan campos {sorted(required - set(data))}")
    for field in required.difference(TEXT):
        data[field] = pd.to_numeric(data[field])
    check(data.anio.eq(year).all(), f"{year}: año equivocado")
    keep = data.resident.eq(1) & data.c208.between(14, 120) & data[weight].gt(0)
    d = data.loc[keep].reset_index(drop=True).copy()
    check(np.isfinite(d[weight]).all() and d.estrato.notna().all(), "Diseño incompleto")
    check(d[KEY + ["llave_panel"]].notna().all().all() and
          all(d[c].str.strip().ne("").all() for c in TEXT), "Llave vacía")
    check(not d.duplicated(KEY).any(), "Entrevistas repetidas")
    check(set(d.mes) == set(range(4, 7) if year == 2026 else range(1, 13))
          and set(d.area) == {1, 2} and set(d.ccdd) == set(range(1, 26)) - {7},
          "Revisar meses y dominios departamentales")
    d["peso"] = d[weight]
    d["mes_ref"] = (year - 1960) * 12 + d.mes - 2
    d["trimestre"] = (d.mes - 1) // 3 + 1
    check(not d.duplicated(PANEL).any(), "Más de una entrevista por llave y trimestre")
    d["he_estrato"] = pd.factorize(d.estrato, sort=True)[0] + 1
    d["he_upm"] = d.groupby(["estrato", "conglomerado"], sort=True).ngroup() + 1
    d["edad"], d["sexo"], d["departamento"] = d.c208, d.c207, d.ccdd
    d["rural"] = d.area.eq(2).astype(int)
    d["status"] = d.ocup300.map({1: 1, 2: 2, 3: 3, 4: 3})
    for name, codes in (("ocupado", [1]), ("activo", [1, 2]), ("desocupado", [2])):
        d[name] = d.status.isin(codes).astype(float).where(d.status.notna())
    employed = d.ocupado.eq(1)
    d["formal"] = (d.informal_p - 1).where(employed & d.informal_p.isin([1, 2]))
    d["informal"] = 1 - d.formal
    for name, codes in (("asalariado", [3, 6, 7]), ("independiente", [1, 2]),
                        ("cuenta", [2]), ("patron", [1]), ("libre", [4, 5, 8, 9, 10]),
                        ("familiar", [4, 5, 9, 10])):
        d[name] = d.c310.isin(codes).astype(int)
    d["estado"] = np.select(
        [employed & d.asalariado.eq(1) & d.formal.eq(1),
         employed & d.asalariado.eq(1) & d.formal.eq(0),
         employed & d.independiente.eq(1), employed & d.libre.eq(1),
         d.status.eq(2), d.status.eq(3)], [1, 2, 3, 4, 5, 6], np.nan)
    d["ingreso"] = d.ingtotp.where(employed)
    d.loc[employed & d.libre.eq(1) & d.ingreso.isna(), "ingreso"] = 0
    d["horas"] = d.whorat.where(d.whorat.between(0, 168))
    d["horas_pri"] = d.c318_t.where(d.c318_t.between(0, 168))
    d["division"] = (d.c309_cod // 100).where(employed)
    d["ocupacion"] = (d.c308_cod // 100).where(employed)
    d["nivel"] = (d.c366 - d.c366.gt(6).astype(int)).where(d.c366.between(1,12) & d.c366.ne(7))
    d["imr"], d["subempleo"] = np.nan, np.nan
    if addon is not None:
        attach_imr(d, addon, year)
    return d.sort_values(PANEL, ignore_index=True)


def panel_fields(data):
    fields = PANEL + "anio mes edad sexo peso estado c301_anio c301_mes c301_dia".split()
    d = data[fields].copy()
    d["fecha"] = pd.to_datetime(dict(year=d.c301_anio, month=d.c301_mes, day=d.c301_dia),
                                 errors="coerce")
    return d.drop(columns=["c301_anio", "c301_mes", "c301_dia"])


def links(base, follow):
    # Fijar la primera entrevista antes de buscar coincidencias. Evaluar los
    # conflictos en ambas olas completas, incluidas las visitas no elegidas.
    history = pd.concat([base, follow], ignore_index=True)
    checks = history.groupby("llave_panel")[["fecha", "sexo"]].nunique()
    conflicts = checks.index[checks.gt(1).any(axis=1)]
    first = base.sort_values("mes").drop_duplicates("llave_panel")
    m = first.merge(follow, on=PANEL, suffixes=("_o", "_d"), validate="one_to_one")
    check(m.anio_d.eq(m.anio_o + 1).all() and m.mes_o.eq(m.mes_d).all(),
          "Cambio en el calendario de las visitas de la EPEN")
    ok = (m.fecha_o.notna() & m.fecha_o.eq(m.fecha_d) & m.sexo_o.eq(m.sexo_d)
          & (m.edad_d - m.edad_o).between(0, 1) & ~m.llave_panel.isin(conflicts))
    return (m.loc[ok].drop(columns=["fecha_o", "fecha_d"])
            .sort_values("llave_panel", ignore_index=True))
