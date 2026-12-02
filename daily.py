"""The daily challenge: guess today's country in up to 10 tries, helped by hints.
Pure rules; the data comes from assets/daily_countries.json and daily_schedule.json."""

import json
import math
import unicodedata
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from pathlib import Path

ASSETS = Path(__file__).parent / "assets"
LAUNCH = date(2026, 12, 2)  # day #1; changing it changes every day's country
MAX_TRIES = 10
POINTS = (1000, 750, 600, 500, 400, 300, 200, 150, 100, 50)
MAX_SUGGESTIONS = 6
EARTH_RADIUS_KM = 6371
DIRECTIONS = ("north", "north_east", "east", "south_east",
              "south", "south_west", "west", "north_west")
SHARE_ARROWS = ("⬆️", "↗️", "➡️", "↘️", "⬇️", "↙️", "⬅️", "↖️")
FAILED = MAX_TRIES  # the last slot of the distribution: not solved


@dataclass(frozen=True)
class DailyCountry:
    code: str
    names: dict[str, str]
    aliases: dict[str, list[str]]
    continent: str
    borders: frozenset[str]
    languages: frozenset[str]
    lat: float
    lon: float

    def name(self, language: str) -> str:
        return self.names.get(language) or self.names["en"]


def load_daily_countries() -> dict[str, DailyCountry]:
    with open(ASSETS / "daily_countries.json", encoding="utf-8") as f:
        data = json.load(f)
    return {
        c["code"]: DailyCountry(
            code=c["code"], names=c["names"], aliases=c["aliases"], continent=c["continent"],
            borders=frozenset(c["borders"]), languages=frozenset(c["languages"]),
            lat=c["lat"], lon=c["lon"],
        )
        for c in data["countries"]
    }


def load_schedule() -> list[str]:
    with open(ASSETS / "daily_schedule.json", encoding="utf-8") as f:
        return json.load(f)["days"]


def day_index(today: date) -> int:
    """0 on the launch day. A phone set before the launch plays day 0."""
    return max(0, (today - LAUNCH).days)


def answer_of(day: int, schedule: list[str]) -> str:
    return schedule[day % len(schedule)]  # wraps around if the schedule ever runs out


def time_to_next(now: datetime) -> timedelta:
    """Until the next local midnight, when a new country comes."""
    midnight = datetime.combine(now.date() + timedelta(days=1), datetime.min.time())
    return midnight - now


def points(tries: int | None) -> int:
    """Points for solving on try `tries` (1-10); None = not solved."""
    return POINTS[tries - 1] if tries else 0


# ---------- Search ----------

def _plain_with_positions(text: str) -> tuple[str, list[int]]:
    """Lowercase, no accents, punctuation as spaces; and where each letter came from."""
    plain, positions = [], []
    for i, ch in enumerate(text):
        for part in unicodedata.normalize("NFKD", ch):
            if unicodedata.combining(part):
                continue
            part = part.lower() if part.isalnum() else " "
            if part == " " and (not plain or plain[-1] == " "):
                continue
            plain.append(part)
            positions.append(i)
    if plain and plain[-1] == " ":
        plain.pop()
        positions.pop()
    return "".join(plain), positions


def plain(text: str) -> str:
    return _plain_with_positions(text)[0]


def _match(query: str, text: str) -> int | None:
    """0 = the text starts with the query, 1 = another word does, None = no match."""
    text = plain(text)
    if text.startswith(query):
        return 0
    if " " + query in text:
        return 1
    return None


def search(query: str, countries, language: str, guessed) -> list[DailyCountry]:
    """Up to MAX_SUGGESTIONS countries not guessed yet, starts-with matches first."""
    query = plain(query)
    if not query:
        return []
    found = []
    for country in countries:
        if country.code in guessed:
            continue
        texts = [country.name(language), *country.aliases.get(language, [])]
        ranks = [r for r in (_match(query, t) for t in texts) if r is not None]
        if ranks:
            found.append((min(ranks), plain(country.name(language)), country))
    found.sort(key=lambda item: item[:2])
    return [country for _, _, country in found[:MAX_SUGGESTIONS]]


def highlight(name: str, query: str) -> tuple[str, str, str]:
    """The name split around the typed part (before, bold, after); no bold if it isn't there."""
    query = plain(query)
    text, positions = _plain_with_positions(name)
    if not query:
        return "", "", name
    if text.startswith(query):
        start = 0
    elif " " + query in text:
        start = text.find(" " + query) + 1
    else:
        return "", "", name
    first = positions[start]
    last = positions[start + len(query) - 1] + 1
    return name[:first], name[first:last], name[last:]


# ---------- Hints ----------

@dataclass(frozen=True)
class Hints:
    correct: bool
    same_continent: bool
    borders: bool
    shares_language: bool
    km: int  # rounded to tens
    direction: int  # index in DIRECTIONS, from the guess towards the answer


def distance_km(a: DailyCountry, b: DailyCountry) -> float:
    """Haversine distance between the capitals."""
    lat1, lon1, lat2, lon2 = map(math.radians, (a.lat, a.lon, b.lat, b.lon))
    h = (math.sin((lat2 - lat1) / 2) ** 2
         + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2)
    return 2 * EARTH_RADIUS_KM * math.asin(math.sqrt(h))


def bearing(a: DailyCountry, b: DailyCountry) -> float:
    """Constant-heading (rhumb line) bearing in degrees: what a flat map shows."""
    lat1, lon1, lat2, lon2 = map(math.radians, (a.lat, a.lon, b.lat, b.lon))
    d_lon = lon2 - lon1
    if abs(d_lon) > math.pi:  # the short way round, across the date line
        d_lon -= math.copysign(2 * math.pi, d_lon)
    d_psi = math.log(math.tan(math.pi / 4 + lat2 / 2) / math.tan(math.pi / 4 + lat1 / 2))
    return math.degrees(math.atan2(d_lon, d_psi)) % 360


def direction(degrees: float) -> int:
    return round(degrees / 45) % 8


def hints(guess: DailyCountry, answer: DailyCountry) -> Hints:
    if guess.code == answer.code:
        return Hints(True, True, True, True, 0, 0)
    return Hints(
        correct=False,
        same_continent=guess.continent == answer.continent,
        borders=answer.code in guess.borders or guess.code in answer.borders,
        shares_language=bool(guess.languages & answer.languages),
        km=int(round(distance_km(guess, answer), -1)),
        direction=direction(bearing(guess, answer)),
    )


def format_km(km: int, thousands: str) -> str:
    return f"{km:,} km".replace(",", thousands)


# ---------- One day's game ----------

def todays_guesses(saved_day: int | None, saved: list[str], today: int) -> list[str]:
    """The saved tries go on the same day; a new date starts a new game."""
    return list(saved) if saved_day == today else []


def solved_on(guesses: list[str], answer: str) -> int | None:
    """The try (1-10) that found the answer, or None."""
    return guesses.index(answer) + 1 if answer in guesses else None


def is_finished(guesses: list[str], answer: str) -> bool:
    return answer in guesses or len(guesses) >= MAX_TRIES


def share_text(day: int, guesses: list[str], answer: str, countries) -> str:
    """Never says the country: only the squares and arrows of each try."""
    tries = solved_on(guesses, answer)
    lines = [f"Flaguessr #{day + 1} · {tries or 'X'}/{MAX_TRIES}"]
    for code in guesses:
        h = hints(countries[code], countries[answer])
        if h.correct:
            lines.append("🟩🟩🟩🎯")
            continue
        squares = ("🟩" if ok else "🟥" for ok in (h.same_continent, h.borders, h.shares_language))
        lines.append("".join(squares) + SHARE_ARROWS[h.direction])
    return "\n".join(lines)


# ---------- Stats over the days ----------

@dataclass
class Stats:
    streak: int = 0  # days in a row solved
    best_streak: int = 0
    played: int = 0
    last_played: int | None = None  # day index
    last_solved: int | None = None
    solves: list[int] = field(default_factory=lambda: [0] * (MAX_TRIES + 1))  # tries 1-10, failed


def add_result(stats: Stats, day: int, tries: int | None) -> Stats:
    """Counts a finished day once; a failed day breaks the streak."""
    if stats.last_played == day:
        return stats
    solves = list(stats.solves)
    solves[(tries - 1) if tries else FAILED] += 1
    streak = 0
    if tries:
        streak = stats.streak + 1 if stats.last_solved == day - 1 else 1
    return Stats(
        streak=streak,
        best_streak=max(stats.best_streak, streak),
        played=stats.played + 1,
        last_played=day,
        last_solved=day if tries else stats.last_solved,
        solves=solves,
    )


def shown_streak(stats: Stats, today: int) -> int:
    """A day gone by without a solve already shows 0."""
    return stats.streak if stats.last_solved in (today, today - 1) else 0


def solves_total(stats: Stats) -> int:
    return sum(stats.solves[:FAILED])
