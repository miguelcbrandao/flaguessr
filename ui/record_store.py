"""Keeps the high scores on the device (Flet's SharedPreferences).

records.py decides keys and what beats a record; this class only stores them.
A copy is kept in memory so screens can show records without waiting.
"""

import asyncio

import flet as ft

from records import KEY_PREFIX, is_new_record
from ui.settings import GameSettings


class RecordStore:
    def __init__(self):
        # Must be created inside the app (main), where Flet can attach it to the page.
        self._prefs = ft.SharedPreferences()
        self._records: dict[str, int] = {}

    async def load(self):
        """Read every saved record into memory. Call once when the app starts.

        Each read is a round trip to the device, so they are all asked at once
        (asyncio.gather) instead of waiting for one before asking the next."""
        keys = await self._prefs.get_keys(KEY_PREFIX)
        values = await asyncio.gather(*(self._prefs.get(key) for key in keys))
        for key, value in zip(keys, values):
            if isinstance(value, int):
                self._records[key] = value

    def best(self, settings: GameSettings) -> int | None:
        return self._records.get(settings.record_key)

    async def clear(self):
        """Delete every record, on the device and in memory."""
        for key in await self._prefs.get_keys(KEY_PREFIX):
            await self._prefs.remove(key)
        self._records.clear()

    async def submit(self, settings: GameSettings, score: int) -> bool:
        """Save `score` if it beats the record for `settings`. True if it did."""
        if not is_new_record(score, self.best(settings)):
            return False
        self._records[settings.record_key] = score
        await self._prefs.set(settings.record_key, score)
        return True
