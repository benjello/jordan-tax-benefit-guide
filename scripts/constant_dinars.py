"""Constant dinars of the guide: one deflator and one reference year, shared by every volume.

Rule 9 of the socle (rediger-un-chapitre.md): a monetary amount followed over time is shown in
current dinars and in constant dinars; the deflator, its links and the reference year live in a
single module of the repository, imported by every figure and used for every static table.

Deflator: the implicit GDP deflator, computed as GDP at current prices over GDP at constant
prices (2023 = 100). The Department of Statistics does not publish it. Source: *Statistical
Yearbook of Jordan 2025*, table 23.1 (current prices, p. 284) and table 23.4 (constant prices,
2023 = 100, p. 287), millions of JD; 2024 and 2025 are provisional. Checked against the PDF
(sources-mena, corpus/jordanie/dos-annuaire-statistique-2025-en.pdf) on 2026-12-07.

Reference year: the last year whose deflator can be computed from published accounts, never a
year to come (2025, provisional accounts). Amounts before 2017 are not converted: the yearbook
gives no constant-price GDP in base 2023 before 2017, and no older base is linked here.

Use:
    import sys; sys.path.insert(0, "../../../scripts")
    import constant_dinars as cd
    cd.en_dinars_constants(259_190_669, 2024)   # JD of 2025
    cd.unite()                                   # "JD of 2025"

Run as a script to print the conversions used by the static tables of the volumes.
"""
from __future__ import annotations

# Yearbook 2025, tables 23.1 and 23.4, "Gross Domestic Product" line, millions of JD.
PIB_COURANT = {2017: 32330, 2018: 33679, 2019: 34535, 2020: 34032, 2021: 35999,
               2022: 37997, 2023: 39848, 2024: 41619, 2025: 43743}
PIB_CONSTANT_2023 = {2017: 35345, 2018: 36000, 2019: 36668, 2020: 36246, 2021: 37606,
                     2022: 38639, 2023: 39848, 2024: 40866, 2025: 42021}
PROVISOIRES = (2024, 2025)
SOURCE = ("Department of Statistics, Statistical Yearbook of Jordan 2025, table 23.1 (p. 284) "
          "and table 23.4 (p. 287)")

# Last year whose deflator is computable from published accounts; never a year to come.
ANNEE_BASE = 2025


def deflateur() -> dict[int, float]:
    """Implicit GDP deflator, 2023 = 100 (calculated, not published)."""
    return {a: 100 * PIB_COURANT[a] / PIB_CONSTANT_2023[a] for a in PIB_COURANT}


def en_dinars_constants(montant: float, annee: int, base: int = ANNEE_BASE) -> float | None:
    """An amount of year `annee` in dinars of `base`; None when the deflator is missing."""
    d = deflateur()
    if annee not in d:
        return None
    return montant * d[base] / d[annee]


def unite(base: int = ANNEE_BASE) -> str:
    return f"JD of {base}"


def note_methode(base: int = ANNEE_BASE) -> str:
    """Sentence for reading notes: index, reference year, coverage, calculated values."""
    return (f"Constant dinars: current amounts multiplied by the ratio of the implicit GDP "
            f"deflator of {base} to that of the year (deflator calculated as GDP at current over "
            f"GDP at constant 2023 prices, {SOURCE}; {', '.join(map(str, PROVISOIRES))} "
            f"provisional); no conversion before 2017. Calculated values, not observed.")


if __name__ == "__main__":
    d = deflateur()
    print("deflator (2023 = 100):", {a: round(v, 1) for a, v in d.items()})
    for libelle, montant, annee in [
        ("NAF budget 2024 actual", 259_190_669, 2024),
        ("example 100 JD of 2021", 100, 2021),
    ]:
        print(libelle, round(en_dinars_constants(montant, annee), 1))
