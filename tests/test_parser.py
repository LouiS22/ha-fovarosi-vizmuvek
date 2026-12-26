import json

import pytest

from custom_components.fovarosi_vizmuvek.const import hardness_category
from custom_components.fovarosi_vizmuvek.parser import Area, ParseError, parse_areas, parse_details, parse_value

from .fixture_data import DATA, DETAILS_PAGE, quality_page, tables


@pytest.mark.parametrize("escape", [True, False])
def test_all_areas(escape):
    areas = parse_areas(quality_page(escape))
    assert len(areas) == len(DATA) == 34
    assert all(len(area.values) == 10 for area in areas.values())
    ids = list(areas)
    assert ids[0] == "budapest_i_kerulet"
    assert ids[22] == "budapest_xxiii_kerulet"
    assert [areas[i].number for i in ids[:23]] == list(range(1, 24))
    assert areas["szazhalombatta"].name == "Százhalombatta"
    assert areas["tokol"].name == "Tököl"


def test_values_match_source():
    areas = list(parse_areas(quality_page()).values())
    keys = ["klor", "kemenyseg", "ammonium", "nitrat", "nitrit", "olom", "arzen", "kalcium", "magnezium", "vezetokepesseg"]
    by_name = {a.name.upper().replace(",", " -"): a for a in areas}
    for line in DATA:
        name, *values = line.split("|")
        for key, text in zip(keys, values, strict=True):
            m = by_name[name.upper()].values[key]
            assert m.below == text.startswith("<")
            assert m.value == float(text.lstrip("< ").replace(",", "."))


def test_script_fallback():
    page = f"<script>var t = {json.dumps(tables())};</script>".replace("</t", "<\\/t")
    assert len(parse_areas(page)) == 34


def test_broken_page():
    with pytest.raises(ParseError):
        parse_areas("<html><table><tr><td>Karbantartás</td></tr></table></html>")


def test_value_forms():
    assert parse_value("1 234,5 mg/l").value == 1234.5
    assert parse_value("- mg/l") is None
    assert parse_value("<0,5 µg/l").below


def test_details():
    d = parse_details(DETAILS_PAGE)
    assert (d["period_from"], d["period_to"]) == ("2025-10-01", "2026-09-30")
    assert d["pdf_url"].startswith("https://www.vizmuvek.hu/files/")
    assert parse_details("<a href='x.pdf'>x</a>") == {}


def test_roundtrip():
    area = parse_areas(quality_page())["tokol"]
    assert Area.from_dict(json.loads(json.dumps(area.as_dict()))) == area


@pytest.mark.parametrize(("value", "key"), [(39, "nagyon_lagy"), (40, "lagy"), (80, "kozepesen_kemeny"), (179, "kozepesen_kemeny"), (180, "kemeny"), (300, "kemeny"), (301, "nagyon_kemeny")])
def test_category(value, key):
    assert hardness_category(value) == key
