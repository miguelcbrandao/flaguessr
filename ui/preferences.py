"""App-wide settings (Settings screen), not GameSettings."""

import flet as ft

from i18n import LANGUAGES

KEY_PREFIX = "pref."
COLORBLIND_KEY = KEY_PREFIX + "colorblind"
FEEDBACK_KEY = KEY_PREFIX + "feedback"
LANGUAGE_KEY = KEY_PREFIX + "language"
THEME_KEY = KEY_PREFIX + "theme"
LAYOUT_KEY = KEY_PREFIX + "layout"
SFX_VOLUME_KEY = KEY_PREFIX + "sfx_volume"

LAYOUTS = ("list", "grid")
DEFAULT_SFX_VOLUME = 0.25

FEEDBACK_SPEEDS = {"Fast": 0.5, "Normal": 1.0, "Slow": 2.0}
DEFAULT_FEEDBACK = "Fast"


class PreferenceStore:
    def __init__(self):
        self._prefs = ft.SharedPreferences()
        self.colorblind = False
        self.feedback_speed = DEFAULT_FEEDBACK
        self.language = None
        self.theme = None
        self.layout = LAYOUTS[0]
        self.sfx_volume = DEFAULT_SFX_VOLUME  # 0.0 (off) to 1.0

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
            self.theme = theme
        layout = await self._prefs.get(LAYOUT_KEY)
        if layout in LAYOUTS:
            self.layout = layout
        volume = await self._prefs.get(SFX_VOLUME_KEY)
        if isinstance(volume, (int, float)) and not isinstance(volume, bool) and 0 <= volume <= 1:
            self.sfx_volume = float(volume)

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

    async def set_layout(self, layout: str):
        self.layout = layout
        await self._prefs.set(LAYOUT_KEY, layout)

    async def set_sfx_volume(self, volume: float):
        self.sfx_volume = min(1.0, max(0.0, volume))
        await self._prefs.set(SFX_VOLUME_KEY, self.sfx_volume)
