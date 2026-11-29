from dataclasses import dataclass, field
from countries import Country
import random

CHOICES_COUNT = 4  # one correct answer + (CHOICES_COUNT - 1) wrong ones

# "flags": a flag, pick its country. "capitals": a country, pick its capital.
# "match": a country, pick its flag (Flags the other way round).
MODES = ("flags", "capitals", "match")
# Which Country field tells the options of a mode apart (two options never share
# it). Match shows flags, but tells them apart by name, exactly like Flags.
ANSWER_FIELDS = {"flags": "name", "capitals": "capital", "match": "name"}

# Starting lives depend on how many flags the player chose: longer games get more.
SHORT_GAME_LIMIT = 50  # fewer flags than this is a short game
SHORT_GAME_LIVES = 3
LONG_GAME_LIVES = 5    # from SHORT_GAME_LIMIT up to 150 flags
ALL_FLAGS_LIVES = 7    # the "All" option


def starting_lives(flag_count: int | None) -> int:
    """Lives for a game of flag_count flags (None = the "All" option)."""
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
    lives: int | None  # None means the "no lives" mode: wrong answers never end the game
    total: int  # how many flags this game has, for showing progress
    # Every country, not just this game's: wrong answers are drawn from here, so there
    # are always enough of them, even on the last flag when `remaining` is empty.
    pool: list[Country] = field(default_factory=list)
    choices: list[Country] = field(default_factory=list)  # options for `current`
    mode: str = "flags"  # the mode of the question on screen (one of MODES)
    # Practice only: the mode of each question in `remaining`, taken together.
    modes: list[str] = field(default_factory=list)
    # Every wrong answer, in order: (the country asked, the option picked, its mode).
    mistakes: list[tuple[Country, Country, str]] = field(default_factory=list)

    @property
    def answer_field(self) -> str:
        """The Country field the current options are told apart by."""
        return ANSWER_FIELDS[self.mode]


def new_game(
    countries: list[Country], unlimited_lives: bool = False, flag_count: int | None = None,
    mode: str = "flags",
) -> Game:
    """Copy and shuffle the countries. flag_count keeps only that many (None = all)."""
    remaining = countries.copy()
    random.shuffle(remaining)
    if flag_count is not None:
        remaining = remaining[:flag_count]
    lives = None if unlimited_lives else starting_lives(flag_count)
    return Game(
        remaining=remaining, current=None, score=0, lives=lives, total=len(remaining),
        pool=countries.copy(), mode=mode,
    )


def new_practice(questions: list[tuple[str, Country]], pool: list[Country]) -> Game:
    """A game of earlier mistakes, (mode, country) each, shuffled: every question
    is asked in its own mode. No lives. Wrong options come from `pool`."""
    questions = questions.copy()
    random.shuffle(questions)
    return Game(
        remaining=[country for _, country in questions], current=None, score=0, lives=None,
        total=len(questions), pool=pool.copy(), modes=[mode for mode, _ in questions],
    )


def next_country(game: Game) -> Country | None:
    """Show the next flag and draw its answer options."""
    if not game.remaining:
        return None
    game.current = game.remaining.pop()
    if game.modes:  # practice: this question's own mode
        game.mode = game.modes.pop()
    game.choices = make_choices(game.current, game.pool, game.answer_field)
    return game.current


def make_choices(
    correct: Country, pool: list[Country], answer_field: str = "name"
) -> list[Country]:
    """The correct country plus random wrong ones, in random order.

    Two separate draws: which countries are the wrong answers (random from the
    pool, never the correct one, no repeats) and where the correct one goes.
    No two options show the same text: Jamaica and Norfolk Island both have
    "Kingston" as capital, so only one of them can appear."""
    seen = {getattr(correct, answer_field)}
    others = []
    for country in pool:
        text = getattr(country, answer_field)
        if text and text not in seen:
            seen.add(text)
            others.append(country)
    wrong = random.sample(others, min(CHOICES_COUNT - 1, len(others)))
    position = random.randint(0, len(wrong))
    return wrong[:position] + [correct] + wrong[position:]


def answer(game: Game, choice: Country) -> bool:
    """Grade the player's choice for the current flag and update score/lives."""
    correct = choice.code == game.current.code
    if correct:
        answer_right(game)
    else:
        answer_wrong(game)
        game.mistakes.append((game.current, choice, game.mode))
    return correct


def flags_shown(game: Game) -> int:
    """How many flags have been shown so far, counting the one on screen."""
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
    """Every flag was answered without losing the last life.
    Losing the last life on the last flag counts as a loss."""
    return not game.remaining and not out_of_lives(game)
