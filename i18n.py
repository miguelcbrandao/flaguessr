"""Translations in assets/i18n/<lang>/; anything missing falls back to English."""

import json
from pathlib import Path

I18N_DIR = Path(__file__).parent / "assets" / "i18n"

LANGUAGES = {"en": "English", "pt": "Português"}
DEFAULT_LANGUAGE = "en"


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
language = DEFAULT_LANGUAGE


def set_language(code: str) -> None:
    """Screens built before keep their texts: rebuild them after this."""
    global language, _texts
    language = code if code in LANGUAGES else DEFAULT_LANGUAGE
    _texts = read(language, "ui")


def t(key: str, **values) -> str:
    """Missing in this language: English. Missing in English too: the key itself."""
    text = _texts.get(key) or _english.get(key) or key
    return text.format(**values) if values else text
