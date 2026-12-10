"""Figure « monthly financial aid of the National Aid Fund, 2015-2022 » (rule 27e).

The chapter cell only calls `figure()`; the series, the conversion and the provenance live here.

Series: monthly financial aid paid in December (end of year), from the annual reports of the
National Aid Fund, the same figures as table tbl-ct-series-monthly of the chapter (read on the
page images, 2026-12-07). Up to 2018 the reports split the aid into recurring and temporary aid:
the figure adds the two. From 2020 the reports give one total. No report for 2019.

Constant dinars: `scripts/constant_dinars.py` (implicit GDP deflator, not the consumer price
index; reference year of the guide); the deflator starts in 2008.

    from figures import monthly_aid
    monthly_aid.onglets()       # rich component (Chart / Data / Sources), chunk `output: asis`
    monthly_aid.figure()        # matplotlib figure; writes figdata/monthly-aid.csv
    monthly_aid.series()        # DataFrame of the figure
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

if "ipykernel" not in sys.modules:  # inline display in a Quarto cell
    matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parents[3] / "scripts"))
import constant_dinars as cd  # noqa: E402

# year: (recurring JD a month, temporary JD a month or None, households, source pages)
RAPPORTS = {
    2015: (5_905_149, 1_121_778, 88_879, "annual report 2015, p. 15 and 21"),
    2016: (6_008_761, 990_420, 89_651, "annual report 2016, p. 9 and 15"),
    2017: (6_831_248, 1_107_237, 79_376 + 13_001, "annual report 2017, p. 17 and 19"),
    2018: (6_531_499, 1_816_295, 73_115 + 26_163, "annual report 2018, p. 13 and 16"),
    2020: (8_680_022, None, 105_642, "annual report 2020, p. 15"),
    2021: (8_465_944, None, 108_443, "annual report 2021, p. 14"),
    2022: (7_867_394, None, 99_049, "annual report 2022, p. 17 and 22"),
}

# Steps named in the prose of the section (rule 27c), with their registry anchors.
MARQUES = [
    (2019, "Takaful-1 created"),
    (2022, "Takaful-1 becomes the UCT,\npaid monthly"),
]

FIGDATA = ICI.parent / "figdata" / "monthly-aid.csv"


def series() -> pd.DataFrame:
    lignes = []
    for annee in range(2015, 2023):
        if annee not in RAPPORTS:
            lignes.append({"year": annee, "households": None, "jd_current": None,
                           f"jd_{cd.ANNEE_BASE}": None, "source": "no annual report for 2019"})
            continue
        recurrent, temporaire, menages, source = RAPPORTS[annee]
        courant = recurrent + (temporaire or 0)
        constant = cd.en_dinars_constants(courant, annee)
        lignes.append({"year": annee, "households": menages, "jd_current": courant,
                       f"jd_{cd.ANNEE_BASE}": None if constant is None else round(constant),
                       "source": f"National Aid Fund, {source}"})
    return pd.DataFrame(lignes)


def ecrire_figdata(df: pd.DataFrame) -> Path:
    FIGDATA.parent.mkdir(exist_ok=True)
    with FIGDATA.open("w", encoding="utf-8") as f:
        f.write("# Monthly financial aid of the National Aid Fund, paid in December, JD a month.\n")
        f.write(f"# {cd.note_methode()}\n")
        df.to_csv(f, index=False)
    return FIGDATA


def figure():
    df = series()
    ecrire_figdata(df)
    return _tracer(df)


SERIE = "naf-monthly-aid"
RAPPORTS_SOURCES = [
    f"National Aid Fund, {src}" + (" of the PDF file" if annee == 2018 else "")
    for annee, (*_, src) in RAPPORTS.items()
]


def onglets(fig_id: str | None = None) -> None:
    """Rich component (rule: every published figure has its Data and Sources tabs).

    Provenance declared here (`register_provenance`), not in catalog.yml. To be called in a
    chunk `#| output: asis` labelled `fig-ct-monthly-aid`; the figdata keeps its file
    `figdata/monthly-aid.csv` (slug)."""
    from socle import figtools_riche as fr

    _lire_references_liste(fr)
    fr.set_lang_resolver(lambda: "en")
    fr.set_entete_figdata("Figure data, generated on {stamp}", label_series="series")
    fr.register_provenance(
        SERIE,
        titre="Monthly financial aid of the National Aid Fund, paid in December, 2015-2022",
        source_ligne=("National Aid Fund, annual reports 2015-2018 and 2020-2022 (no report "
                      "for 2019)."),
        caveats=cd.note_methode(),
        sources_detail=[{"nom": n} for n in RAPPORTS_SOURCES],
        unite="JD a month, current and of " + str(cd.ANNEE_BASE),
        perimetre=("Recurring plus temporary monthly aid up to 2018, one total from 2020; "
                   "excludes Takaful-1, the Unified Cash Transfer, the emergency transfers and "
                   "the winter aid."))
    df = series()
    fig = _tracer(df)
    col = f"jd_{cd.ANNEE_BASE}"
    fr.figure_tabs(
        fig, df, SERIE, slug="monthly-aid", nominal=False, fig_id=fig_id,
        caption=("Monthly financial aid of the National Aid Fund, paid in December, "
                 "2015-2022, million JD a month (current and of 2025)"),
        colonnes_table={"year": "Year", "households": "Households paid",
                        "jd_current": "JD a month, current", col: f"JD a month, of {cd.ANNEE_BASE}"},
        generated="{{< meta date >}}")


def _lire_references_liste(fr) -> None:
    """Workaround until the socle after 656fe41 (fix of `_ref_index`, socle backlog
    2026-12-10): the socle up to 656fe41 expects references.json as {"items": [...]}, the guide
    has a bare CSL-JSON list. Remove when uv.lock moves past the fix."""
    import functools
    import json

    try:
        fr._ref_index()
    except AttributeError:
        @functools.lru_cache(maxsize=1)
        def _index():
            idx = {}
            for base in (Path.cwd(), *Path.cwd().parents):
                rj = base / "references.json"
                if rj.exists():
                    items = json.loads(rj.read_text(encoding="utf-8"))
                    for e in items if isinstance(items, list) else items.get("items", []):
                        idx.setdefault(e.get("id"), e)
            return idx
        fr._ref_index = _index


def _tracer(df: pd.DataFrame):
    m = 1e6
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    ax.plot(df["year"], df["jd_current"] / m, marker="o", color="#1f4e79",
            label="Current JD")
    col = f"jd_{cd.ANNEE_BASE}"
    ax.plot(df["year"], df[col] / m, marker="s", linestyle="--", color="#c55a11",
            label=cd.unite())
    for annee, texte in MARQUES:
        ax.axvline(annee, color="grey", linewidth=0.8, linestyle=":")
        droite = annee == max(a for a, _ in MARQUES)
        ax.text(annee - 0.08 if droite else annee + 0.08, 0.3, texte, fontsize=8,
                color="dimgrey", va="bottom", ha="right" if droite else "left")
    ax.set_ylim(0, 10.5)
    ax.set_xlim(2014.6, 2022.6)
    ax.set_xticks(range(2015, 2023))
    ax.set_ylabel("Million JD a month")
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, loc="lower left", bbox_to_anchor=(0, 0.12))
    fig.tight_layout()
    return fig


if __name__ == "__main__":
    print(series().to_string(index=False))
