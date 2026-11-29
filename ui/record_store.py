import asyncio

import flet as ft

from records import KEY_PREFIX, best_of_mode, is_new_record
from ui.settings import GameSettings


class RecordStore:
    def __init__(self):
        self._prefs = ft.SharedPreferences()
        self._records: dict[str, int] = {}

    async def load(self):
        keys = await self._prefs.get_keys(KEY_PREFIX)
        values = await asyncio.gather(*(self._prefs.get(key) for key in keys))
        for key, value in zip(keys, values):
            if isinstance(value, int):
                self._records[key] = value

    def best(self, settings: GameSettings) -> int | None:
        return self._records.get(settings.record_key)

    def best_of_mode(self, mode: str) -> int | None:
        return best_of_mode(self._records, mode)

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
