# Tests for countries.py, using the real assets/countries.json.

from countries import load_countries, with_capitals, for_level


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
