"""When to ask for a Play Store review. Pure rules; ui/review_store.py stores the state."""

from datetime import date, timedelta

MIN_GAMES = 5
ASK_INTERVAL = timedelta(days=15)
MAX_ASKS = 3  # Play never tells the app whether the player rated, so stop after a few
GOOD_DAILY_TRIES = 3  # solved on one of the first tries
GOOD_DAILY_SOLVES = 2  # not on the very first solved day


def may_ask(games_finished: int, asks: int, last_ask: date | None, today: date) -> bool:
    if games_finished < MIN_GAMES or asks >= MAX_ASKS:
        return False
    return last_ask is None or today - last_ask >= ASK_INTERVAL


def beat_previous_record(won: bool, previous_best: int | None, score: int) -> bool:
    """A first record doesn't count: the player should already know the game."""
    return won and previous_best is not None and score > previous_best


def good_daily(tries: int | None, solves: int, asked_before: bool) -> bool:
    """`solves` counts today's too; this moment asks only once."""
    return (not asked_before and tries is not None and tries <= GOOD_DAILY_TRIES
            and solves >= GOOD_DAILY_SOLVES)
