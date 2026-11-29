"""Keeps a set of country codes per mode on the device: the progress (codes
guessed right) and the mistakes to practice (codes still missed) are each one.

progress.py decides the format; this class only stores it. A copy is kept in
memory, like RecordStore does.
"""

import asyncio

import flet as ft

from game import MODES
from progress import decode, encode


class CodeStore:
    def __init__(self, prefix):
        # Must be created inside the app (main), where Flet can attach it to the page.
        self._prefs = ft.SharedPreferences()
        self._prefix = prefix  # progress.KEY_PREFIX or progress.MISTAKES_PREFIX
        self._codes: dict[str, set[str]] = {mode: set() for mode in MODES}

    async def load(self):
        """Read every mode's codes into memory. Call once when the app starts."""
        texts = await asyncio.gather(*(self._prefs.get(self._prefix + m) for m in MODES))
        for mode, text in zip(MODES, texts):
            self._codes[mode] = decode(text if isinstance(text, str) else None)

    def known(self, mode: str) -> set[str]:
        return self._codes[mode]

    def count(self) -> int:
        """How many codes, in every mode together."""
        return sum(len(codes) for codes in self._codes.values())

    async def add(self, mode: str, code: str):
        await self._change(mode, code, add=True)

    async def remove(self, mode: str, code: str):
        await self._change(mode, code, add=False)

    async def _change(self, mode, code, add):
        # Saves only when something actually changes.
        codes = self._codes[mode]
        if (code in codes) == add:
            return
        if add:
            codes.add(code)
        else:
            codes.discard(code)
        await self._prefs.set(self._prefix + mode, encode(codes))

    async def clear(self):
        """Forget every mode's codes, on the device and in memory."""
        for mode in MODES:
            await self._prefs.remove(self._prefix + mode)
            self._codes[mode] = set()
