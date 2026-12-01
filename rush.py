"""Time Rush: answer until the clock runs out. Pure rules; the screen ticks the clock."""

import random
from dataclasses import dataclass, field

from countries import Country
from game import Game, next_country

DURATIONS = (30, 60, 90)
DEFAULT_DURATION = 60
PENALTY = 3  # seconds a mistake costs (never points)
POINTS_PER_RIGHT = 10  # like Classic
SHOWN_RESULTS = 30  # the end screen's grid


@dataclass
class Clock:
    duration: int
    left: float = field(init=False)

    def __post_init__(self):
        self.left = float(self.duration)


def tick(clock: Clock, seconds: float) -> None:
    # Rounded: float leftovers like 1e-15 would keep the clock from ever ending.
    clock.left = max(0.0, round(clock.left - seconds, 6))


def penalize(clock: Clock) -> None:
    tick(clock, PENALTY)


def is_up(clock: Clock) -> bool:
    return clock.left <= 0


def new_rush(countries: list[Country], mode: str) -> Game:
    """No lives and no flag count: the questions come in shuffled rounds."""
    return Game(remaining=[], current=None, score=0, lives=None, total=0,
                pool=countries.copy(), mode=mode)


def next_rush_country(game: Game) -> Country:
    """Without repeats until every country was asked, then a new shuffled round
    that doesn't start with the one just asked."""
    if not game.remaining:
        round_ = game.pool.copy()
        random.shuffle(round_)
        if len(round_) > 1 and round_[-1] == game.current:  # next_country() takes the last
            round_[0], round_[-1] = round_[-1], round_[0]
        game.remaining = round_
    return next_country(game)


def correct(game: Game) -> int:
    return sum(game.results)


def score(game: Game) -> int:
    return correct(game) * POINTS_PER_RIGHT


def mistakes(game: Game) -> int:
    return len(game.results) - correct(game)


def shown_results(game: Game) -> list[bool]:
    return game.results[-SHOWN_RESULTS:]
