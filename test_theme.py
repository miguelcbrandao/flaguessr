import re
from dataclasses import fields
from pathlib import Path

import pytest

from i18n import DEFAULT_LANGUAGE, read
from countries import REGION_NAMES
from game import MODES
from ui.theme import DEFAULT_THEME, THEMES, Palette, palette, set_theme, style_of, theme_for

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
