# Tests for countries.py, using the real assets/countries.json.

from countries import load_countries, with_capitals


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
