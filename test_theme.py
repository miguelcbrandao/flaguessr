# Tests for the themes in ui/theme.py.

import re
from dataclasses import fields
from pathlib import Path

import pytest

from i18n import DEFAULT_LANGUAGE, read
from ui.theme import DEFAULT_THEME, THEMES, Palette, palette, set_theme

ASSETS = Path(__file__).parent / "assets"


@pytest.fixture(autouse=True)
def back_to_default():
    yield
    set_theme(DEFAULT_THEME)


@pytest.mark.parametrize("name", THEMES)
def test_every_theme_is_complete(name):
    # Real colors, an existing background image, and a name in the translations.
    colors = THEMES[name]
    for f in fields(Palette):
        value = getattr(colors, f.name)
        if f.name == "background":
            assert (ASSETS / value).exists(), value
        elif f.name == "faded":
            assert 0 < value < 1
        else:
            assert re.fullmatch(r"#[0-9A-Fa-f]{6}", value), (f.name, value)
    assert f"theme.{name}" in read(DEFAULT_LANGUAGE, "ui")


def test_set_theme_changes_the_shared_palette_in_place():
    # Screens import `palette` once; switching must change that same object.
    shared = palette
    set_theme("dark")
    assert shared.background == THEMES["dark"].background
    set_theme("no-such-theme")  # a theme removed in a later version
    assert shared.background == THEMES[DEFAULT_THEME].background
