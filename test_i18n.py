# Tests for i18n.py and the translation files in assets/i18n/.

import re

import pytest

import i18n
from countries import load_countries, with_capitals
from i18n import DEFAULT_LANGUAGE, LANGUAGES, device_language, read, set_language, t
from ui.settings import ANSWER_FIELDS, MODES

OTHER_LANGUAGES = [code for code in LANGUAGES if code != DEFAULT_LANGUAGE]


@pytest.fixture(autouse=True)
def back_to_english():
    # t() keeps the language between calls; every test starts and ends in English.
    set_language(DEFAULT_LANGUAGE)
    yield
    set_language(DEFAULT_LANGUAGE)


def placeholders(text):
    return set(re.findall(r"{(\w+)}", text))


# --- the screens' texts ------------------------------------------------------------

@pytest.mark.parametrize("code", OTHER_LANGUAGES)
def test_every_language_has_exactly_the_english_keys(code):
    # A missing key would show English in the middle of another language; an extra
    # one is a typo (a key the code never asks for).
    assert set(read(code, "ui")) == set(read(DEFAULT_LANGUAGE, "ui"))


@pytest.mark.parametrize("code", OTHER_LANGUAGES)
def test_translations_keep_the_same_placeholders(code):
    # "Best: {best}" translated without {best} would lose the number.
    english = read(DEFAULT_LANGUAGE, "ui")
    for key, text in read(code, "ui").items():
        assert placeholders(text) == placeholders(english[key]), key


@pytest.mark.parametrize("mode", MODES)
def test_every_mode_has_its_texts_and_answer_field(mode):
    # A new mode only needs a line in MODES and ANSWER_FIELDS, plus these texts.
    english = read(DEFAULT_LANGUAGE, "ui")
    for family in ("mode", "noun", "count_question", "count_all", "setup.full_hint"):
        assert f"{family}.{mode}" in english
    assert mode in ANSWER_FIELDS


def test_every_language_folder_is_listed():
    folders = {path.name for path in i18n.I18N_DIR.iterdir() if path.is_dir()}
    assert folders == set(LANGUAGES)


def test_t_fills_placeholders_and_translates():
    assert t("game.best", best=340) == "Best: 340"
    set_language("pt")
    assert t("game.best", best=340) == "Recorde: 340"


def test_a_missing_key_shows_itself():
    assert t("no.such.key") == "no.such.key"


def test_an_unknown_language_falls_back_to_english():
    set_language("xx")
    assert i18n.language == DEFAULT_LANGUAGE
    assert t("game.over") == "Game over"


# --- the phone's language ----------------------------------------------------------

def test_the_phones_first_known_language_wins():
    assert device_language(["pt", "en"]) == "pt"
    assert device_language(["de", "pt"]) == "pt"  # German isn't translated yet


def test_no_known_language_means_english():
    assert device_language(["de", "fr"]) == DEFAULT_LANGUAGE
    assert device_language([]) == DEFAULT_LANGUAGE


# --- country names and capitals ----------------------------------------------------

@pytest.mark.parametrize("code", OTHER_LANGUAGES)
def test_every_country_has_a_translated_name(code):
    names = read(code, "countries")
    codes = {c.code for c in load_countries()}
    assert set(names) == codes


@pytest.mark.parametrize("code", OTHER_LANGUAGES)
def test_capitals_file_covers_every_capital_if_present(code):
    capitals = read(code, "capitals")
    if not capitals:
        pytest.skip(f"no {code}/capitals.json yet: capitals show in English")
    # Every place the Capitals mode asks about has its capital translated. Extra
    # entries (places the game treats as having no capital) are simply unused.
    translated = {code for code, capital in capitals.items() if capital}
    asked = {c.code for c in with_capitals(load_countries())}
    assert asked - translated == set()


def test_translated_countries_keep_codes_tiers_and_regions():
    english = load_countries()
    portuguese = load_countries("pt")
    assert [(c.code, c.tier, c.region) for c in portuguese] == [
        (c.code, c.tier, c.region) for c in english
    ]
    brazil = next(c for c in portuguese if c.code == "BR")
    assert brazil.name == "Brasil"


def test_places_without_a_capital_stay_without_one():
    portuguese = {c.code: c for c in load_countries("pt")}
    assert portuguese["AQ"].capital is None  # Antarctica


@pytest.mark.parametrize("code", OTHER_LANGUAGES)
def test_no_two_countries_share_a_name(code):
    # Two options with the same text would make a question impossible.
    names = [c.name for c in load_countries(code)]
    assert len(names) == len(set(names))


@pytest.mark.parametrize("code", list(LANGUAGES))
def test_capitals_are_one_short_name(code):
    # A capital is one name that fits an answer button: no "(administrative) and
    # ..." phrases, which would be cut off and stand out from the other options.
    for country in with_capitals(load_countries(code)):
        assert len(country.capital) <= 30 and "(" not in country.capital, country.code
