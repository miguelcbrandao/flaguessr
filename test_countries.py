# Tests for countries.py, using the real assets/countries.json.

from countries import (
    REGION_NAMES, load_countries, with_capitals, for_level, for_region, game_pool,
)


def by_code(countries):
    return {c.code: c for c in countries}


def test_capital_gaps_in_the_json_are_fixed_in_code():
    countries = by_code(load_countries())
    assert countries["FM"].capital == "Palikir"    # Micronesia
    assert countries["PW"].capital == "Ngerulmud"  # Palau


def test_with_capitals_drops_only_places_without_a_capital():
    countries = load_countries()
    capitals = with_capitals(countries)
    assert all(c.capital for c in capitals)
    dropped = {c.code for c in countries} - {c.code for c in capitals}
    assert "AQ" in dropped            # Antarctica has no capital
    assert "BR" not in dropped        # Brazil does
    assert len(capitals) == len(countries) - 7


def test_every_country_has_a_tier():
    assert all(c.tier in (1, 2, 3) for c in load_countries())


def test_levels_use_the_chosen_tiers():
    countries = load_countries()
    assert {c.tier for c in for_level(countries, 1)} == {1}
    assert {c.tier for c in for_level(countries, 2)} == {1, 2}
    assert {c.tier for c in for_level(countries, 3)} == {3}


def test_hard_level_is_only_the_hard_countries():
    hard = {c.code for c in for_level(load_countries(), 3)}
    assert "BR" not in hard and "US" not in hard  # famous
    assert "QA" not in hard and "KZ" not in hard  # intermediate
    assert "TV" in hard  # Tuvalu


def test_every_level_has_enough_countries_for_four_choices():
    countries = load_countries()
    for level in (1, 2, 3):
        assert len(for_level(countries, level)) >= 4
        assert len(with_capitals(for_level(countries, level))) >= 4



# --- continents --------------------------------------------------------------------

def test_every_country_has_one_of_the_five_regions():
    assert {c.region for c in load_countries()} == set(REGION_NAMES)


def test_json_continents_are_grouped():
    countries = {c.code: c for c in load_countries()}
    assert countries["AU"].region == "Oceania"   # "Australia" in the JSON
    assert countries["US"].region == "Americas"  # "North America"
    assert countries["MX"].region == "Americas"  # "Central America"
    assert countries["BR"].region == "Americas"  # "South America"


def test_a_continent_ignores_the_level():
    countries = load_countries()
    europe = for_region(countries, "Europe")
    for level in (1, 2, 3):
        assert game_pool(countries, level, "Europe") == europe
    assert {c.tier for c in europe} == {1, 2, 3}


def test_no_continent_uses_the_level():
    countries = load_countries()
    assert game_pool(countries, 3, None) == for_level(countries, 3)


def test_every_continent_has_enough_for_four_choices():
    countries = load_countries()
    for region in REGION_NAMES:
        assert len(for_region(countries, region)) >= 4
        assert len(with_capitals(for_region(countries, region))) >= 4


# --- flag images ---------------------------------------------------------------------

def test_every_country_has_a_flag_png():
    # The app shows assets/flags/<code>.png (rendered by tools/render_flags.py).
    # Rerun that script, then this test, whenever countries or flags change.
    from pathlib import Path
    flags = Path(__file__).parent / "assets" / "flags"
    missing = [c.code for c in load_countries() if not (flags / f"{c.code.lower()}.png").exists()]
    assert missing == []
