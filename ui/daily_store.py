import asyncio
from datetime import date

import flet as ft

from daily import decode_days, encode_days, next_streak, shown_streak

KEY_PREFIX = "daily."
KEYS = ("day", "streak", "best", "score", "results", "days")


class DailyStore:
    def __init__(self):
        self._prefs = ft.SharedPreferences()
        self._forget()

    def _forget(self):
        self.last_day: date | None = None
        self.streak = 0
        self.best = 0
        self.score = 0
        self.results: list[bool] = []
        self.days: set[date] = set()

    async def load(self):
        values = await asyncio.gather(*(self._prefs.get(KEY_PREFIX + k) for k in KEYS))
        day, streak, best, score, results, days = values
        if isinstance(day, str):
            self.last_day = date.fromisoformat(day)
            self.streak, self.best, self.score = streak or 0, best or 0, score or 0
            self.results = [r == "1" for r in results or ""]
            self.days = decode_days(days) | {self.last_day}

    def played(self, today: date) -> bool:
        return self.last_day == today

    def shown_streak(self, today: date) -> int:
        return shown_streak(self.last_day, self.streak, today)

    async def submit(self, today: date, score: int, results: list[bool]):
        """Save today's first try; later tries of the same day are ignored."""
        if self.played(today):
            return
        self.streak = next_streak(self.last_day, self.streak, today)
        self.last_day, self.score, self.results = today, score, results
        self.best = max(self.best, score)
        self.days.add(today)
        values = (today.isoformat(), self.streak, self.best, score,
                  "".join("1" if r else "0" for r in results), encode_days(self.days, today))
        await asyncio.gather(
            *(self._prefs.set(KEY_PREFIX + k, v) for k, v in zip(KEYS, values))
        )

    async def clear(self):
        """Forget the challenge history ("Delete records")."""
        await asyncio.gather(*(self._prefs.remove(KEY_PREFIX + k) for k in KEYS))
        self._forget()
