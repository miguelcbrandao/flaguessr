# Tests for countries.py, using the real assets/countries.json.

from countries import (
    DEFAULT_TIERS, REGION_NAMES, TIERS, load_countries, with_capitals, for_tiers, for_region,
    game_pool,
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


def test_each_difficulty_is_only_its_own_tier():
    # Difficulties are exclusive now: Medium alone no longer includes Easy.
    countries = load_countries()
    for tier in TIERS:
        assert {c.tier for c in for_tiers(countries, {tier})} == {tier}


def test_ticked_difficulties_add_up():
    countries = load_countries()
    assert {c.tier for c in for_tiers(countries, {1, 3})} == {1, 3}
    assert len(for_tiers(countries, set(TIERS))) == len(countries)


def test_default_is_easy_plus_medium():
    assert DEFAULT_TIERS == {1, 2}


def test_hard_is_only_the_hard_countries():
    hard = {c.code for c in for_tiers(load_countries(), {3})}
    assert "BR" not in hard and "US" not in hard  # famous
    assert "QA" not in hard and "KZ" not in hard  # intermediate
    assert "TV" in hard  # Tuvalu


def test_every_difficulty_alone_has_enough_countries_for_four_choices():
    # Quick and Full play the whole world, so any single tick must be playable.
    countries = load_countries()
    for tier in TIERS:
        assert len(for_tiers(countries, {tier})) >= 4
        assert len(with_capitals(for_tiers(countries, {tier}))) >= 4


# --- continents --------------------------------------------------------------------

def test_every_country_has_one_of_the_five_regions():
    assert {c.region for c in load_countries()} == set(REGION_NAMES)


def test_json_continents_are_grouped():
    countries = {c.code: c for c in load_countries()}
    assert countries["AU"].region == "Oceania"   # "Australia" in the JSON
    assert countries["US"].region == "Americas"  # "North America"
    assert countries["MX"].region == "Americas"  # "Central America"
    assert countries["BR"].region == "Americas"  # "South America"


def test_a_continent_is_filtered_by_the_difficulties_too():
    countries = load_countries()
    pool = game_pool(countries, {1}, "Europe")
    assert pool and all(c.region == "Europe" and c.tier == 1 for c in pool)
    # Every tier ticked = the whole continent, as continents were before.
    assert game_pool(countries, set(TIERS), "Europe") == for_region(countries, "Europe")


def test_no_continent_means_the_whole_world():
    countries = load_countries()
    assert game_pool(countries, {3}, None) == for_tiers(countries, {3})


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


def test_every_continent_is_playable_with_the_default_difficulties():
    # The default (Easy + Medium) must never leave a continent card disabled.
    countries = load_countries()
    for region in REGION_NAMES:
        assert len(game_pool(countries, DEFAULT_TIERS, region)) >= 4
        assert len(game_pool(with_capitals(countries), DEFAULT_TIERS, region)) >= 4


def test_outdated_capitals_in_the_json_are_fixed_in_code():
    countries = by_code(load_countries())
    assert countries["KZ"].capital == "Astana"
    assert countries["BI"].capital == "Gitega"
