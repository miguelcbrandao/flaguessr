import re
from dataclasses import fields
from pathlib import Path

import pytest

from i18n import DEFAULT_LANGUAGE, LANGUAGES, read
from countries import REGION_NAMES, load_countries, with_capitals
from game import MODES
from ui.theme import (
    CHAR_WIDTH, CHOICE_MAX_LINES, CHOICE_MIN_SIZE, DEFAULT_THEME, GRID_CHOICE_MIN_SIZE, THEMES,
    Palette, fit_size, palette, set_theme, style_of, theme_for, wrapped_lines,
)
from ui.widgets import GRID_LABEL_WIDTH, LIST_LABEL_WIDTH

ASSETS = Path(__file__).parent / "assets"


def is_color(value):
    return re.fullmatch(r"#[0-9A-Fa-f]{6}(,(0|1|0?\.\d+))?", value) is not None


@pytest.fixture(autouse=True)
def back_to_default():
    yield
    set_theme(DEFAULT_THEME)


@pytest.mark.parametrize("name", THEMES)
def test_every_theme_is_complete(name):
    colors = THEMES[name]
    for f in fields(Palette):
        value = getattr(colors, f.name)
        if f.name == "background":
            assert (ASSETS / value).exists(), value
        elif f.name == "faded":
            assert 0 < value < 1
        elif f.name == "mode_colors":
            assert set(value) == set(MODES)
            for color, soft in value.values():
                assert is_color(color) and is_color(soft), (name, f.name)
        elif f.name == "card_border":
            assert value is None or is_color(value), (name, f.name)
        elif f.name == "difficulty":
            assert len(value) == 3 and all(is_color(c) for c in value), (name, f.name)
        elif f.name == "region_colors":
            assert set(value) == set(REGION_NAMES)
            assert all(is_color(c) for c in value.values()), (name, f.name)
        else:
            assert is_color(value), (f.name, value)
    assert f"style.{style_of(name)}" in read(DEFAULT_LANGUAGE, "ui")


def test_set_theme_changes_the_shared_palette_in_place():
    shared = palette
    set_theme("modern_dark")
    assert shared.background == THEMES["modern_dark"].background
    set_theme("no-such-theme")
    assert shared.background == THEMES[DEFAULT_THEME].background


def test_old_saved_theme_names_still_work():
    set_theme("dark")
    assert palette.background == THEMES["classic_dark"].background
    set_theme("classic")
    assert palette.background == THEMES["classic_light"].background


def test_every_style_has_both_brightnesses():
    from ui.theme import BRIGHTNESSES, STYLES
    assert set(THEMES) == {theme_for(s, b) for s in STYLES for b in BRIGHTNESSES}


def test_a_short_name_keeps_the_full_size():
    assert fit_size("Brazil", 140, 2, 18, 15) == 18


def test_a_long_name_shrinks_but_never_below_the_minimum():
    assert fit_size("Heard & McDonald Islands", 140, 2, 18, 12) == 16
    assert fit_size("A very very long name that cannot fit anywhere at all", 140, 2, 18, 15) == 15


def test_a_word_longer_than_a_line_breaks_inside():
    assert wrapped_lines("Jayawardenepura", 10) == 2
    assert wrapped_lines("Sri Jayawardenepura Kotte", 30) == 1


@pytest.mark.parametrize("language", list(LANGUAGES))
def test_every_answer_fits_its_button_at_the_minimum_size(language):
    countries = load_countries(language)
    texts = [c.name for c in countries] + [c.capital for c in with_capitals(countries)]
    for width, size in ((GRID_LABEL_WIDTH, GRID_CHOICE_MIN_SIZE),
                        (LIST_LABEL_WIDTH, CHOICE_MIN_SIZE)):
        line_chars = int(width / (CHAR_WIDTH * size))
        for text in texts:
            assert wrapped_lines(text, line_chars) <= CHOICE_MAX_LINES, text
