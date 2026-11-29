"""The daily challenge: the same questions for every player, seeded by the date."""

import random
from datetime import date, timedelta

from countries import Country
from game import MODES

TIERS_PER_MODE = (1, 2, 2, 3)
QUESTIONS = len(MODES) * len(TIERS_PER_MODE)
MAX_SCORE = QUESTIONS * 10


def daily_questions(day: date, pools: dict[str, list[Country]]) -> list[tuple[str, Country]]:
    """Per mode one country per entry of TIERS_PER_MODE. `pools` must be in data order."""
    draw = random.Random(day.isoformat())
    used: set[str] = set()
    questions = []
    for mode in MODES:
        for tier in TIERS_PER_MODE:
            options = [c for c in pools[mode] if c.tier == tier and c.code not in used]
            country = draw.choice(options)
            used.add(country.code)
            questions.append((mode, country))
    draw.shuffle(questions)
    return questions


def next_streak(last_day: date | None, streak: int, today: date) -> int:
    """The streak after today's first try."""
    if last_day == today:
        return streak
    if last_day == today - timedelta(days=1):
        return streak + 1
    return 1


def shown_streak(last_day: date | None, streak: int, today: date) -> int:
    """0 once a whole day went by without playing."""
    return streak if last_day in (today, today - timedelta(days=1)) else 0


def grid(results: list[bool], total: int = QUESTIONS) -> str:
    """The result as squares to share: 🟩 right, 🟥 wrong, ⬜ not answered."""
    squares = ["🟩" if right else "🟥" for right in results]
    return "".join(squares + ["⬜"] * (total - len(results)))


def week(today: date) -> list[date]:
    """Monday to Sunday of today's week."""
    monday = today - timedelta(days=today.weekday())
    return [monday + timedelta(days=i) for i in range(7)]


def encode_days(days: set[date], today: date) -> str:
    """Only this week's days are kept: the home shows nothing older."""
    kept = sorted(d for d in days if d in week(today))
    return ",".join(d.isoformat() for d in kept)


def decode_days(text: str | None) -> set[date]:
    return {date.fromisoformat(d) for d in text.split(",")} if text else set()
