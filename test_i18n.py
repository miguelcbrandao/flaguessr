import re

import pytest

import i18n
from countries import load_countries, with_capitals
from i18n import DEFAULT_LANGUAGE, LANGUAGES, device_language, read, set_language, t
from game import ANSWER_FIELDS, MODES

OTHER_LANGUAGES = [code for code in LANGUAGES if code != DEFAULT_LANGUAGE]


@pytest.fixture(autouse=True)
def back_to_english():
    set_language(DEFAULT_LANGUAGE)
    yield
    set_language(DEFAULT_LANGUAGE)


def placeholders(text):
    return set(re.findall(r"{(\w+)}", text))


@pytest.mark.parametrize("code", OTHER_LANGUAGES)
def test_every_language_has_exactly_the_english_keys(code):
    assert set(read(code, "ui")) == set(read(DEFAULT_LANGUAGE, "ui"))


@pytest.mark.parametrize("code", OTHER_LANGUAGES)
def test_translations_keep_the_same_placeholders(code):
    english = read(DEFAULT_LANGUAGE, "ui")
    for key, text in read(code, "ui").items():
        assert placeholders(text) == placeholders(english[key]), key


@pytest.mark.parametrize("mode", MODES)
def test_every_mode_has_its_texts_and_answer_field(mode):
    english = read(DEFAULT_LANGUAGE, "ui")
    for family in ("mode", "noun", "count_question", "count_all"):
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


def test_the_phones_first_known_language_wins():
    assert device_language(["pt", "en"]) == "pt"
    assert device_language(["de", "pt"]) == "pt"


def test_no_known_language_means_english():
    assert device_language(["de", "fr"]) == DEFAULT_LANGUAGE
    assert device_language([]) == DEFAULT_LANGUAGE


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
    assert portuguese["AQ"].capital is None


@pytest.mark.parametrize("code", list(LANGUAGES))
def test_no_two_countries_share_a_name(code):
    names = [c.name for c in load_countries(code)]
    assert len(names) == len(set(names))


@pytest.mark.parametrize("code", list(LANGUAGES))
def test_capitals_are_one_short_name(code):
    for country in with_capitals(load_countries(code)):
        assert len(country.capital) <= 30 and "(" not in country.capital, country.code
