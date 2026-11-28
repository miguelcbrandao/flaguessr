import json
from pathlib import Path
from dataclasses import dataclass

DATA_FILE = Path(__file__).parent / "assets" / "countries.json" #create file path relative to parent so it works on mobile

# The JSON is never edited by hand; gaps in it are fixed here, by country code.
# These two countries have a capital, but the downloaded data leaves it empty.
CAPITAL_FIXES = {
    "FM": "Palikir",    # Federated States of Micronesia
    "PW": "Ngerulmud",  # Palau
}


@dataclass #dataclass so it standardizes all object properties
class Country:
    name: str
    code: str
    capital: str | None = None  # None for places without a capital (e.g. Antarctica)


def load_countries() -> list[Country]:
    all_countries = []
    with open(DATA_FILE, encoding="utf-8") as f:
        data = json.load(f)
    for item in data:
        code = item["code"]
        capital = CAPITAL_FIXES.get(code) or item.get("capital_name") or None
        all_countries.append(Country(name=item["name"], code=code, capital=capital))
    return all_countries


def with_capitals(countries: list[Country]) -> list[Country]:
    """Only the countries that have a capital: the ones the Capitals mode can ask about."""
    return [c for c in countries if c.capital]


if __name__ == "__main__":
    countries = load_countries()
    print(len(countries))
    print(countries[:3])
