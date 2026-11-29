"""Translations: every text the player sees, in the chosen language.

All translations live in assets/i18n/, one folder per language:
    <lang>/ui.json         the screens' texts: key -> text
    <lang>/countries.json  country names: code -> name     (optional)
    <lang>/capitals.json   capitals:      code -> capital  (optional)

English is the base: assets/i18n/en/ui.json has every key, and countries and
capitals come from assets/countries.json itself. Anything missing in another
language falls back to English, so a half-done translation still runs.

Adding a language: a new folder with those files, and one line in LANGUAGES.
Only what is shown is translated; keys, constants and stored values (records,
progress, settings) stay in English, so changing language never loses them.
"""

import json
from pathlib import Path

I18N_DIR = Path(__file__).parent / "assets" / "i18n"

# Language code -> its name, written in that language (that's how players look
# for their own). The order is the order of the buttons in Settings.
LANGUAGES = {"en": "English", "pt": "Português"}
DEFAULT_LANGUAGE = "en"  # when the phone's language isn't one of LANGUAGES


def read(language: str, name: str) -> dict[str, str]:
    """One translation file as a dict; an empty one if the language lacks it."""
    path = I18N_DIR / language / f"{name}.json"
    if not path.exists():
        return {}
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def device_language(codes: list[str]) -> str:
    """The first of the phone's languages ("pt", "en", ...) that the app has."""
    for code in codes:
        if code in LANGUAGES:
            return code
    return DEFAULT_LANGUAGE


_english = read(DEFAULT_LANGUAGE, "ui")
_texts = _english
language = DEFAULT_LANGUAGE  # the language t() translates into


def set_language(code: str) -> None:
    """Translate into `code` from now on. Screens built before keep their texts,
    so the app rebuilds them after calling this."""
    global language, _texts
    language = code if code in LANGUAGES else DEFAULT_LANGUAGE
    _texts = read(language, "ui")


def t(key: str, **values) -> str:
    """The text for `key` in the current language, e.g. t("game.best", best=340).

    `values` fill the {placeholders} in the text. Missing in this language:
    the English text. Missing in English too: the key itself, so a forgotten
    text is easy to spot on screen."""
    text = _texts.get(key) or _english.get(key) or key
    return text.format(**values) if values else text
