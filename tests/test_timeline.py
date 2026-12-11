"""Frozen test of the timeline figure of the subsidies volume (fig-sub-timeline): every step of the
scheme file has a short label, the five turning points are the ruptures and candidate ruptures,
and the heading spans follow the series of the cache."""
from __future__ import annotations

import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "site" / "en" / "subsidies"))

from figures import timeline  # noqa: E402


def test_turning_points():
    df = timeline.evenements()
    tournants = df[df["kind"].isin(["rupture", "candidate rupture"])]
    assert list(tournants["start"]) == ["1988", "1996", "2018", "2008-02", "2012-11-14"]
    assert set(tournants[tournants["kind"] == "rupture"]["start"]) == {"2018", "2012-11-14"}


def test_heading_spans():
    df = timeline.evenements()
    plages = {(r["label"], r["start"], r["end"])
              for _i, r in df[df["kind"] == "budget heading"].iterrows()}
    assert plages == {
        ("Staple foodstuffs", "2007", "2008"), ("Staple foodstuffs", "2013", "2017"),
        ("Foodstuffs and fuels", "2009", "2012"), ("Fodder", "2018", "2018"),
        ("Wheat and fodder", "2021", "2022"), ("Goods", "2023", "2024"),
        ("Fuel compensation", "2012", "2014"), ("Cash support (art. 255)", "2018", "2018"),
        ("Cash support (art. 255-256)", "2019", "2020"),
    }


def test_every_mark_is_placed():
    df = timeline.evenements()
    assert all(timeline._cle(r) in timeline.POSITION for _i, r in df.iterrows())
