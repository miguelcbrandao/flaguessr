"""Builds assets/daily_countries.json, the countries of the daily challenge.

Names come from the app (countries.json + i18n), continents and borders from
countries.json, capitals with coordinates and official languages from Wikidata
(CC0, https://www.wikidata.org), fetched when this runs. Coordinates stay the
app's where both name the same capital. The choices below fix
what Wikidata leaves open or lists too broadly.

    python tools/build_daily_countries.py
"""

import json
import sys
import unicodedata
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

from countries import REGIONS, load_countries  # noqa: E402
from i18n import LANGUAGES  # noqa: E402

OUT_FILE = ROOT / "app" / "src" / "main" / "assets" / "daily_countries.json"

# The 193 UN members, plus the two observer states Vatican City and Palestine.
GUESSABLE = """
AD AE AF AG AL AM AO AR AT AU AZ BA BB BD BE BF BG BH BI BJ BN BO BR BS BT BW BY BZ
CA CD CF CG CH CI CL CM CN CO CR CU CV CY CZ DE DJ DK DM DO DZ EC EE EG ER ES ET FI
FJ FM FR GA GB GD GE GH GM GN GQ GR GT GW GY HN HR HT HU ID IE IL IN IQ IR IS IT JM
JO JP KE KG KH KI KM KN KP KR KW KZ LA LB LC LI LK LR LS LT LU LV LY MA MC MD ME MG
MH MK ML MM MN MR MT MU MV MW MX MY MZ NA NE NG NI NL NO NP NR NZ OM PA PE PG PH PK
PL PT PW PY QA RO RS RU RW SA SB SC SD SE SG SI SK SL SM SN SO SR SS ST SV SY SZ TD
TG TH TJ TL TM TN TO TR TT TV TZ UA UG US UY UZ VC VE VN VU WS YE ZA ZM ZW
VA PS
""".split()

# Countries with more than one capital in Wikidata: the one the game measures from.
CAPITAL_CHOICES = {
    "BJ": ("Porto-Novo", "Official capital; the government sits in Cotonou."),
    "BO": ("La Paz", "Seat of government; the constitutional capital is Sucre."),
    "ID": ("Jakarta", "Nusantara is planned but not yet the working capital."),
    "IL": ("Jerusalem", "Seat of government."),
    "LK": ("Sri Jayawardenepura Kotte", "Official capital; Colombo is next to it."),
    "MY": ("Kuala Lumpur", "Official capital; the government sits in Putrajaya."),
    "NL": ("Amsterdam", "Official capital; the government sits in The Hague."),
    "PS": ("Ramallah", "Administrative seat."),
    "SZ": ("Mbabane", "Executive capital; Lobamba is the royal and legislative one."),
    "YE": ("Sanaa", "Constitutional capital; the government also works from Aden."),
    "ZA": ("Pretoria", "Executive capital; Cape Town and Bloemfontein are the others."),
}

# Same city, spelled differently (both in plain()): countries.json -> Wikidata.
SAME_CAPITAL = {
    "saintjohns": ("stjohns",),
    "saintgeorges": ("stgeorges",),
    "tarawa": ("southtarawa",),
    "nursultan": ("astana",),
    "naypyitaw": ("naypyidaw",),
    "yaren": ("yarendistrict",),
    "nukualofa": ("nukuʻalofa",),
    "oslo": ("q585",),  # Oslo's Wikidata item, returned without an English label
}

# Wikidata also lists regional and minority languages: only the national ones count here.
LANGUAGE_CHOICES = {
    "AF": ["prs", "pus"],
    "BA": ["bos", "hrv", "srp"],
    "CN": ["zho"],
    "DZ": ["ara", "ber"],
    "EC": ["spa"],
    "ES": ["spa"],
    "GB": ["eng"],
    "GE": ["kat"],
    "IQ": ["ara", "kur"],
    "MX": ["spa"],
    "NO": ["nor"],
    "PL": ["pol"],
    "PT": ["por"],
    "RU": ["rus"],
    "SE": ["swe"],
    "SI": ["slv"],
    "US": ["eng"],
    "UY": ["spa"],
}
# countries.json lists a land border that doesn't exist.
NOT_BORDERS = {("LK", "IN")}

# Two codes for the same language: counted as one.
SAME_LANGUAGE = {"cmn": "zho", "prs": "fas", "nob": "nor", "nno": "nor", "zgh": "ber"}  # ber: Tamazight
SIGN_LANGUAGE = "Sign Lang"

# Other names a player may type. Official names come from the app; these are extra.
ALIASES = {
    "en": {
        "AE": ["UAE", "Emirates"],
        "BA": ["Bosnia"],
        "CD": ["Congo-Kinshasa", "DRC"],
        "CF": ["CAR"],
        "CG": ["Congo-Brazzaville"],
        "CI": ["Cote d'Ivoire"],
        "CV": ["Cabo Verde"],
        "CZ": ["Czech Republic"],
        "DO": ["DR"],
        "FM": ["Federated States of Micronesia"],
        "GB": ["UK", "Britain", "Great Britain", "England"],
        "KP": ["DPRK"],
        "KR": ["Korea"],
        "LA": ["Laos"],
        "MC": ["Monaco"],
        "MK": ["Macedonia"],
        "MM": ["Burma"],
        "NL": ["Holland"],
        "PS": ["State of Palestine"],
        "SZ": ["Swaziland"],
        "TL": ["East Timor"],
        "TR": ["Turkiye"],
        "US": ["USA", "US", "United States", "America"],
        "VA": ["Vatican", "Holy See"],
    },
    "pt": {
        "AE": ["Emirados"],
        "BA": ["Bósnia"],
        "CD": ["Congo-Kinshasa", "RDC", "República Democrática do Congo"],
        "CG": ["Congo-Brazzaville"],
        "CV": ["Cabo Verde"],
        "CZ": ["República Tcheca", "Chéquia"],
        "GB": ["UK", "Grã-Bretanha", "Inglaterra"],
        "KR": ["Coreia"],
        "MK": ["Macedônia"],
        "MM": ["Birmânia"],
        "NL": ["Holanda"],
        "SZ": ["Suazilândia"],
        "TL": ["Timor-Leste", "Timor"],
        "US": ["EUA", "Estados Unidos", "América"],
        "VA": ["Vaticano", "Santa Sé"],
    },
}


def sparql(query):
    url = "https://query.wikidata.org/sparql?" + urllib.parse.urlencode({"query": query})
    request = urllib.request.Request(url, headers={
        "Accept": "application/sparql-results+json",
        "User-Agent": "flag-quiz-data-script/1.0",
    })
    with urllib.request.urlopen(request, timeout=120) as response:
        return json.load(response)["results"]["bindings"]


def fetch_capitals(values):
    rows = sparql(f"""
        SELECT ?code ?capLabel ?coord WHERE {{
          VALUES ?code {{ {values} }}
          ?c wdt:P297 ?code . ?c p:P36 ?s . ?s ps:P36 ?cap .
          FILTER NOT EXISTS {{ ?s pq:P582 [] }}
          ?cap wdt:P625 ?coord .
          SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }}
        }}""")
    capitals = {}
    for row in rows:
        code, name = row["code"]["value"], row["capLabel"]["value"]
        lon, lat = row["coord"]["value"].removeprefix("Point(").removesuffix(")").split()
        chosen = CAPITAL_CHOICES.get(code, (None,))[0]
        if code not in capitals or name == chosen:
            capitals[code] = (name, round(float(lat), 5), round(float(lon), 5))
    return capitals


def fetch_languages(values):
    rows = sparql(f"""
        SELECT ?code ?l3 ?lLabel WHERE {{
          VALUES ?code {{ {values} }}
          ?c wdt:P297 ?code . ?c p:P37 ?s . ?s ps:P37 ?l . ?l wdt:P220 ?l3 .
          FILTER NOT EXISTS {{ ?s pq:P582 [] }}
          SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }}
        }}""")
    languages = {}
    for row in rows:
        if SIGN_LANGUAGE in row["lLabel"]["value"]:
            continue
        code = row["l3"]["value"]
        languages.setdefault(row["code"]["value"], set()).add(SAME_LANGUAGE.get(code, code))
    return languages


def plain(text):
    text = unicodedata.normalize("NFKD", text or "")
    return "".join(ch for ch in text if ch.isalnum()).lower()


def same_place(a, b):
    """The app's coordinates are kept when both sources name the same capital."""
    return bool(b) and (plain(a) == plain(b) or plain(a) in SAME_CAPITAL.get(plain(b), ()))


def main():
    assert len(GUESSABLE) == len(set(GUESSABLE)) == 195
    values = " ".join(f'"{code}"' for code in GUESSABLE)
    capitals = fetch_capitals(values)
    languages = fetch_languages(values)
    for code, chosen in LANGUAGE_CHOICES.items():
        languages[code] = {SAME_LANGUAGE.get(c, c) for c in chosen}

    raw = {c["code"]: c for c in json.load(open(ROOT / "app" / "src" / "main" / "assets" / "countries.json", encoding="utf-8"))}
    names = {lang: {c.code: c.name for c in load_countries(lang)} for lang in LANGUAGES}
    guessable = set(GUESSABLE)

    out = []
    for code in sorted(GUESSABLE):
        capital, lat, lon = capitals[code]
        if same_place(capital, raw[code].get("capital_name")):
            capital = raw[code]["capital_name"]
            lat, lon = raw[code]["capital_latitude"], raw[code]["capital_longitude"]
        else:
            print(f"{code}: {capital} from Wikidata (countries.json: {raw[code].get('capital_name')})")
        entry = {
            "code": code,
            "names": {lang: names[lang][code] for lang in LANGUAGES},
            "aliases": {lang: ALIASES[lang][code] for lang in LANGUAGES if code in ALIASES[lang]},
            "continent": REGIONS[raw[code]["continent"]],
            "borders": sorted(b for b in raw[code]["borders"]
                              if b in guessable and (code, b) not in NOT_BORDERS),
            "languages": sorted(languages[code]),
            "capital": capital,
            "lat": lat,
            "lon": lon,
        }
        if code in CAPITAL_CHOICES:
            assert same_place(CAPITAL_CHOICES[code][0], capital), (code, capital)
            entry["capital_note"] = CAPITAL_CHOICES[code][1]
        out.append(entry)

    data = {
        "source": "Names, continents and borders: the app's countries.json. Capitals, "
                  "coordinates and official languages (ISO 639-3): Wikidata, CC0. "
                  "Built by tools/build_daily_countries.py.",
        "countries": out,
    }
    with open(OUT_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(f"{len(out)} countries -> {OUT_FILE.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
