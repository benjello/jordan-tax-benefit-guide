"""Constant dinars of the guide: one deflator and one reference year, shared by every volume.

Rule 9 of the socle (rediger-un-chapitre.md): a monetary amount followed over time is shown in
current dinars and in constant dinars; the deflator, its links and the reference year live in a
single module of the repository, imported by every figure and used for every static table.

Deflator: the implicit GDP deflator (2023 = 100), read from the series cache of the guide,
``data/seriescache/jo-deflateur-pib.csv`` (catalog.yml, written by scripts/series_budget.py):
published by the Department of Statistics for 2008-2024 (national accounts databank, PX-Web,
table 13; 2024 provisional), calculated for 2025 only as GDP at current over constant prices
(Statistical Yearbook of Jordan 2025, tables 23.1 and 23.4; provisional).

GDP deflator, not consumer price index. The deflator measures the prices of everything produced
in Jordan (consumption, investment, exports, government); the consumer price index (CPI, base
2018, framework volume) measures the prices of a basket of household consumption. They differ,
notably with the price of imported energy (imports are in the CPI, not in GDP). The guide uses
the deflator for every amount in constant dinars; a statement on purchasing power must say that
the deflator, not the CPI, is used, or quote the CPI.

Reference year: the last year whose deflator can be derived from published accounts, never a
year to come (2025, provisional accounts). Amounts before 2008 are not converted (base 2023
starts in 2008; the base 1994 series is not linked).

Use:
    import sys; sys.path.insert(0, "../../../scripts")
    import constant_dinars as cd
    cd.en_dinars_constants(259_190_669, 2024)   # JD of 2025
    cd.unite()                                   # "JD of 2025"

Run as a script to print the conversions used by the static tables of the volumes.
"""
from __future__ import annotations

import csv
from pathlib import Path

CACHE = Path(__file__).resolve().parent.parent / "data" / "seriescache" / "jo-deflateur-pib.csv"
PROVISOIRES = (2024, 2025)


def _lire() -> tuple[dict[int, float], dict[int, str]]:
    with open(CACHE, encoding="utf-8") as f:
        lignes = list(csv.DictReader(f))
    return ({int(r["periode"]): float(r["valeur"]) for r in lignes},
            {int(r["periode"]): r["source"] for r in lignes})


_DEFLATEUR, _SOURCES = _lire()
PREMIERE, DERNIERE = min(_DEFLATEUR), max(_DEFLATEUR)

# Last year whose deflator is computable from published accounts; never a year to come.
ANNEE_BASE = 2025


def deflateur() -> dict[int, float]:
    """Implicit GDP deflator, 2023 = 100 (published 2008-2024, calculated 2025)."""
    return dict(_DEFLATEUR)


def sources() -> dict[int, str]:
    """Source of the deflator, year by year (column « source » of the cache)."""
    return dict(_SOURCES)


def en_dinars_constants(montant: float, annee: int, base: int = ANNEE_BASE) -> float | None:
    """An amount of year `annee` in dinars of `base`; None when the deflator is missing."""
    d = deflateur()
    if annee not in d:
        return None
    return montant * d[base] / d[annee]


def unite(base: int = ANNEE_BASE) -> str:
    return f"JD of {base}"


def note_methode(base: int = ANNEE_BASE) -> str:
    """Sentence for reading notes: index (GDP deflator, not CPI), reference year, coverage."""
    calc = [a for a, src in _SOURCES.items() if src.startswith("calculated")]
    return (f"Constant dinars: current amounts multiplied by the ratio of the implicit GDP "
            f"deflator of {base} to that of the year (2023 = 100; Department of Statistics, "
            f"national accounts databank, table 13, {PREMIERE}-{max(set(_DEFLATEUR) - set(calc))}"
            f"; {', '.join(map(str, calc))} calculated from the Statistical Yearbook of Jordan "
            f"2025, tables 23.1 and 23.4; {', '.join(map(str, PROVISOIRES))} provisional). "
            f"The GDP deflator is not the consumer price index. No conversion before "
            f"{PREMIERE}. Calculated values, not observed.")


if __name__ == "__main__":
    d = deflateur()
    print("deflator (2023 = 100):", {a: round(v, 1) for a, v in d.items()})
    for libelle, montant, annee in [
        ("NAF budget 2024 actual", 259_190_669, 2024),
        ("example 100 JD of 2021", 100, 2021),
    ]:
        print(libelle, round(en_dinars_constants(montant, annee), 1))
