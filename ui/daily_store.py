import asyncio
import json
from dataclasses import asdict

import flet as ft

from daily import Stats, add_result, todays_guesses

KEY_PREFIX = "challenge."
DAY_KEY = KEY_PREFIX + "day"
GUESSES_KEY = KEY_PREFIX + "guesses"
STATS_KEY = KEY_PREFIX + "stats"
REVIEW_KEY = KEY_PREFIX + "review_asked"
MIGRATED_KEY = KEY_PREFIX + "migrated"
OLD_KEYS = tuple("daily." + k for k in ("day", "streak", "best", "score", "results", "days"))


class DailyStore:
    """Today's tries, saved after each one, and the stats over the days."""

    def __init__(self):
        self._prefs = ft.SharedPreferences()
        self.day: int | None = None
        self.guesses: list[str] = []
        self.stats = Stats()
        self.review_asked = False

    async def load(self):
        await self._migrate()
        day, guesses, stats, asked = await asyncio.gather(
            *(self._prefs.get(k) for k in (DAY_KEY, GUESSES_KEY, STATS_KEY, REVIEW_KEY))
        )
        self.day = day if isinstance(day, int) else None
        self.guesses = guesses.split(",") if isinstance(guesses, str) and guesses else []
        self.stats = Stats(**json.loads(stats)) if isinstance(stats, str) else Stats()
        self.review_asked = asked is True

    async def _migrate(self):
        """The old 12-question challenge's data goes, once."""
        if await self._prefs.get(MIGRATED_KEY):
            return
        await asyncio.gather(*(self._prefs.remove(k) for k in OLD_KEYS))
        await self._prefs.set(MIGRATED_KEY, True)

    def guesses_for(self, today: int) -> list[str]:
        return todays_guesses(self.day, self.guesses, today)

    async def save_guesses(self, today: int, guesses: list[str]):
        self.day, self.guesses = today, list(guesses)
        await asyncio.gather(
            self._prefs.set(DAY_KEY, today),
            self._prefs.set(GUESSES_KEY, ",".join(guesses)),
        )

    async def finish(self, today: int, tries: int | None):
        self.stats = add_result(self.stats, today, tries)
        await self._prefs.set(STATS_KEY, json.dumps(asdict(self.stats)))

    async def mark_review_asked(self):
        self.review_asked = True
        await self._prefs.set(REVIEW_KEY, True)

    async def clear(self):
        """"Delete records": the stats go; today's game stays, so it can't be played twice."""
        self.stats = Stats()
        await self._prefs.remove(STATS_KEY)
