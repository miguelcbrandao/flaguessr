"""Keeps each mode's progress (flags guessed right at least once) on the device.

progress.py decides the format and the counting; this class only stores it.
A copy is kept in memory, like RecordStore does.
"""

import asyncio

import flet as ft

from progress import decode, encode, progress_key
from ui.settings import MODES


class ProgressStore:
    def __init__(self):
        # Must be created inside the app (main), where Flet can attach it to the page.
        self._prefs = ft.SharedPreferences()
        self._known: dict[str, set[str]] = {mode: set() for mode in MODES}

    async def load(self):
        """Read every mode's progress into memory. Call once when the app starts."""
        texts = await asyncio.gather(*(self._prefs.get(progress_key(m)) for m in MODES))
        for mode, text in zip(MODES, texts):
            self._known[mode] = decode(text if isinstance(text, str) else None)

    def known(self, mode: str) -> set[str]:
        return self._known[mode]

    async def add(self, mode: str, code: str):
        """Remember a right answer. Saves only when the flag is new to the player."""
        if code in self._known[mode]:
            return
        self._known[mode].add(code)
        await self._prefs.set(progress_key(mode), encode(self._known[mode]))

    async def clear(self):
        """Forget every mode's progress, on the device and in memory."""
        for mode in MODES:
            await self._prefs.remove(progress_key(mode))
            self._known[mode] = set()
