"""The player's settings (the Settings screen), kept on the device.

Not to be confused with GameSettings (ui/settings.py), which are the choices
for one game. These are app-wide and survive closing the app.
"""

import flet as ft

from i18n import LANGUAGES

KEY_PREFIX = "pref."
COLORBLIND_KEY = KEY_PREFIX + "colorblind"
FEEDBACK_KEY = KEY_PREFIX + "feedback"
LANGUAGE_KEY = KEY_PREFIX + "language"
THEME_KEY = KEY_PREFIX + "theme"

# How long the green/red answer colors stay on screen, by option label.
FEEDBACK_SPEEDS = {"Fast": 0.5, "Normal": 1.0, "Slow": 2.0}
DEFAULT_FEEDBACK = "Fast"


class PreferenceStore:
    def __init__(self):
        # Must be created inside the app (main), where Flet can attach it to the page.
        self._prefs = ft.SharedPreferences()
        # Defaults until load() reads the saved values.
        self.colorblind = False  # adds a ✓ / ✗ mark to the answers, not just colors
        self.feedback_speed = DEFAULT_FEEDBACK
        # A code from i18n.LANGUAGES once the player picks one; None until then,
        # which means "the phone's language".
        self.language = None
        self.theme = None  # a name from ui.theme.THEMES; None until picked: the default

    async def load(self):
        colorblind = await self._prefs.get(COLORBLIND_KEY)
        if isinstance(colorblind, bool):
            self.colorblind = colorblind
        speed = await self._prefs.get(FEEDBACK_KEY)
        if speed in FEEDBACK_SPEEDS:
            self.feedback_speed = speed
        language = await self._prefs.get(LANGUAGE_KEY)
        if language in LANGUAGES:
            self.language = language
        theme = await self._prefs.get(THEME_KEY)
        if isinstance(theme, str):
            self.theme = theme  # ui.theme.set_theme falls back if it no longer exists

    @property
    def feedback_seconds(self):
        return FEEDBACK_SPEEDS[self.feedback_speed]

    async def set_colorblind(self, on: bool):
        self.colorblind = on
        await self._prefs.set(COLORBLIND_KEY, on)

    async def set_language(self, code: str):
        self.language = code
        await self._prefs.set(LANGUAGE_KEY, code)

    async def set_theme(self, name: str):
        self.theme = name
        await self._prefs.set(THEME_KEY, name)

    async def set_feedback_speed(self, label: str):
        self.feedback_speed = label
        await self._prefs.set(FEEDBACK_KEY, label)
