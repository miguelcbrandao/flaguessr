from dataclasses import dataclass, field
from countries import Country
import random

CHOICES_COUNT = 4

MODES = ("flags", "capitals", "match")
ANSWER_FIELDS = {"flags": "name", "capitals": "capital", "match": "name"}

SHORT_GAME_LIMIT = 50
SHORT_GAME_LIVES = 3
LONG_GAME_LIVES = 5
ALL_FLAGS_LIVES = 7


def starting_lives(flag_count: int | None) -> int:
    """flag_count None = the "All" option."""
    if flag_count is None:
        return ALL_FLAGS_LIVES
    if flag_count < SHORT_GAME_LIMIT:
        return SHORT_GAME_LIVES
    return LONG_GAME_LIVES


@dataclass
class Game:
    remaining: list[Country]
    current: Country | None
    score: int
    lives: int | None
    total: int
    pool: list[Country] = field(default_factory=list)
    choices: list[Country] = field(default_factory=list)
    mode: str = "flags"
    modes: list[str] = field(default_factory=list)
    mistakes: list[tuple[Country, Country, str]] = field(default_factory=list)
    results: list[bool] = field(default_factory=list)
    rng: random.Random = field(default_factory=random.Random)

    @property
    def answer_field(self) -> str:
        return ANSWER_FIELDS[self.mode]


def new_game(
    countries: list[Country], unlimited_lives: bool = False, flag_count: int | None = None,
    mode: str = "flags",
) -> Game:
    remaining = countries.copy()
    random.shuffle(remaining)
    if flag_count is not None:
        remaining = remaining[:flag_count]
    lives = None if unlimited_lives else starting_lives(flag_count)
    return Game(
        remaining=remaining, current=None, score=0, lives=lives, total=len(remaining),
        pool=countries.copy(), mode=mode,
    )


def new_mixed_game(
    questions: list[tuple[str, Country]], pool: list[Country], seed: str | None = None
) -> Game:
    """Questions as (mode, country), each asked in its own mode, no lives.
    The same seed gives the same order and options (the daily challenge)."""
    rng = random.Random(seed)
    questions = questions.copy()
    rng.shuffle(questions)
    return Game(
        remaining=[country for _, country in questions], current=None, score=0, lives=None,
        total=len(questions), pool=pool.copy(), modes=[mode for mode, _ in questions],
        rng=rng,
    )


def next_country(game: Game) -> Country | None:
    if not game.remaining:
        return None
    game.current = game.remaining.pop()
    if game.modes:
        game.mode = game.modes.pop()
    game.choices = make_choices(game.current, game.pool, game.answer_field, game.rng)
    return game.current


def make_choices(
    correct: Country, pool: list[Country], answer_field: str = "name", rng=random
) -> list[Country]:
    """Never two options with the same text (Jamaica and Norfolk Island share "Kingston")."""
    seen = {getattr(correct, answer_field)}
    others = []
    for country in pool:
        text = getattr(country, answer_field)
        if text and text not in seen:
            seen.add(text)
            others.append(country)
    wrong = rng.sample(others, min(CHOICES_COUNT - 1, len(others)))
    position = rng.randint(0, len(wrong))
    return wrong[:position] + [correct] + wrong[position:]


def answer(game: Game, choice: Country) -> bool:
    correct = choice.code == game.current.code
    if correct:
        answer_right(game)
    else:
        answer_wrong(game)
        game.mistakes.append((game.current, choice, game.mode))
    game.results.append(correct)
    return correct


def flags_shown(game: Game) -> int:
    """Counting the one on screen."""
    return game.total - len(game.remaining)


def answer_right(game: Game) -> None:
    game.score += 10


def answer_wrong(game: Game) -> None:
    game.score -= 5
    if game.lives is not None:
        game.lives -= 1
    if game.score < 0:
        game.score = 0


def out_of_lives(game: Game) -> bool:
    return game.lives is not None and game.lives == 0


def is_over(game: Game) -> bool:
    return out_of_lives(game) or not game.remaining


def is_won(game: Game) -> bool:
    """Losing the last life on the last flag is a loss."""
    return not game.remaining and not out_of_lives(game)
