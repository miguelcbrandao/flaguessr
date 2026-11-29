import json
from pathlib import Path
from dataclasses import dataclass

DATA_FILE = Path(__file__).parent / "assets" / "countries.json" #create file path relative to parent so it works on mobile
# Our own data, kept apart from the downloaded JSON: country code -> tier
# (1 = very well known, 2 = intermediate, 3 = hard). Missing codes count as 3.
DIFFICULTY_FILE = Path(__file__).parent / "assets" / "difficulty.json"

# Which tiers each difficulty level asks about. Hard is tier 3 alone: testers found
# it too easy when it also included the intermediate countries.
LEVEL_TIERS = {1: {1}, 2: {1, 2}, 3: {3}}

# The JSON's "continent" values grouped into the 5 continents players pick from.
# The JSON splits the Americas in three and keeps Australia apart from Oceania.
REGIONS = {
    "Africa": "Africa",
    "Asia": "Asia",
    "Europe": "Europe",
    "North America": "Americas",
    "Central America": "Americas",
    "South America": "Americas",
    "Oceania": "Oceania",
    "Australia": "Oceania",
}
REGION_NAMES = ["Africa", "Americas", "Asia", "Europe", "Oceania"]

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
    tier: int = 3  # 1 = very well known, 2 = intermediate, 3 = hard
    region: str | None = None  # one of REGION_NAMES


def load_countries() -> list[Country]:
    all_countries = []
    with open(DATA_FILE, encoding="utf-8") as f:
        data = json.load(f)
    with open(DIFFICULTY_FILE, encoding="utf-8") as f:
        tiers = json.load(f)
    for item in data:
        code = item["code"]
        capital = CAPITAL_FIXES.get(code) or item.get("capital_name") or None
        tier = tiers.get(code, 3)
        region = REGIONS.get(item.get("continent"))
        all_countries.append(
            Country(name=item["name"], code=code, capital=capital, tier=tier, region=region)
        )
    return all_countries


def for_level(countries: list[Country], level: int) -> list[Country]:
    """The countries a difficulty level asks about (see LEVEL_TIERS)."""
    return [c for c in countries if c.tier in LEVEL_TIERS[level]]


def for_region(countries: list[Country], region: str) -> list[Country]:
    """The countries of one continent (one of REGION_NAMES)."""
    return [c for c in countries if c.region == region]


def game_pool(countries: list[Country], level: int, region: str | None) -> list[Country]:
    """The countries a game asks about: a chosen continent uses all of its
    countries and ignores the level; "All" (region None) uses the level."""
    if region is not None:
        return for_region(countries, region)
    return for_level(countries, level)


def with_capitals(countries: list[Country]) -> list[Country]:
    """Only the countries that have a capital: the ones the Capitals mode can ask about."""
    return [c for c in countries if c.capital]


if __name__ == "__main__":
    countries = load_countries()
    print(len(countries))
    print(countries[:3])
