import asyncio
from datetime import date

import flet as ft

from review import may_ask

GAMES_KEY = "review.games"
ASKS_KEY = "review.asks"
LAST_ASK_KEY = "review.last_ask"


class ReviewStore:
    """Not cleared by "Delete records": a reset would let the asks start over."""

    def __init__(self):
        self._prefs = ft.SharedPreferences()
        self.games_finished = 0
        self.asks = 0
        self.last_ask: date | None = None

    async def load(self):
        games, asks, last_ask = await asyncio.gather(
            *(self._prefs.get(k) for k in (GAMES_KEY, ASKS_KEY, LAST_ASK_KEY))
        )
        self.games_finished = games if isinstance(games, int) else 0
        self.asks = asks if isinstance(asks, int) else 0
        self.last_ask = date.fromisoformat(last_ask) if isinstance(last_ask, str) else None

    def may_ask(self, today: date) -> bool:
        return may_ask(self.games_finished, self.asks, self.last_ask, today)

    async def finish_game(self):
        self.games_finished += 1
        await self._prefs.set(GAMES_KEY, self.games_finished)

    async def asked(self, today: date):
        self.asks += 1
        self.last_ask = today
        await asyncio.gather(
            self._prefs.set(ASKS_KEY, self.asks),
            self._prefs.set(LAST_ASK_KEY, today.isoformat()),
        )
