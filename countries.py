import json
from pathlib import Path
from dataclasses import dataclass

import i18n

DATA_FILE = Path(__file__).parent / "assets" / "countries.json"
DIFFICULTY_FILE = Path(__file__).parent / "assets" / "difficulty.json"

TIERS = (1, 2, 3)
DEFAULT_TIERS = frozenset({1, 2})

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

CAPITAL_FIXES = {
    "FM": "Palikir",
    "PW": "Ngerulmud",
    "KZ": "Astana",
    "BI": "Gitega",
    "GQ": "Ciudad de la Paz",
    "LK": "Sri Jayawardenepura Kotte",
}


@dataclass
class Country:
    name: str
    code: str
    capital: str | None = None
    tier: int = 3
    region: str | None = None


def load_countries(language: str = i18n.DEFAULT_LANGUAGE) -> list[Country]:
    """Names and capitals in `language`; codes, tiers and regions never change."""
    names = i18n.read(language, "countries")
    capitals = i18n.read(language, "capitals")
    all_countries = []
    with open(DATA_FILE, encoding="utf-8") as f:
        data = json.load(f)
    with open(DIFFICULTY_FILE, encoding="utf-8") as f:
        tiers = json.load(f)
    for item in data:
        code = item["code"]
        capital = CAPITAL_FIXES.get(code) or item.get("capital_name") or None
        if capital:
            capital = capitals.get(code, capital)
        tier = tiers.get(code, 3)
        region = REGIONS.get(item.get("continent"))
        all_countries.append(
            Country(name=names.get(code, item["name"]), code=code, capital=capital, tier=tier, region=region)
        )
    return all_countries


def for_tiers(countries: list[Country], tiers) -> list[Country]:
    """The countries of the ticked difficulties (a set of tiers)."""
    return [c for c in countries if c.tier in tiers]


def for_region(countries: list[Country], region: str) -> list[Country]:
    """The countries of one continent (one of REGION_NAMES)."""
    return [c for c in countries if c.region == region]


def game_pool(countries: list[Country], tiers, region: str | None) -> list[Country]:
    """The ticked tiers, and the continent if one was chosen (None = world)."""
    pool = for_tiers(countries, tiers)
    if region is not None:
        pool = for_region(pool, region)
    return pool


def with_capitals(countries: list[Country]) -> list[Country]:
    """Only the countries that have a capital: the ones the Capitals mode can ask about."""
    return [c for c in countries if c.capital]


if __name__ == "__main__":
    countries = load_countries()
    print(len(countries))
    print(countries[:3])
