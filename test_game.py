# Tests for game.py. Run them with:  python -m pytest
# Each test sets up a small situation and checks one rule, especially at the
# edge where the rule kicks in (score floor, last life, last country).
# Before adding one, check that no test below already covers that rule.

from countries import Country
from game import (
    starting_lives, new_game, new_practice, next_country, flags_shown, answer_wrong, is_over,
    is_won, CHOICES_COUNT, make_choices, answer,
)

# new_game() without flag_count is the "All" option, so tests start with these lives.
STARTING_LIVES = starting_lives(None)


def make_countries(n):
    # Small fake lists keep tests fast and make the "last country" case easy to reach.
    return [Country(name=f"Country {i}", code=f"C{i}") for i in range(n)]


def answer_right_once(game):
    answer(game, game.current)


def answer_wrong_once(game):
    answer(game, next(c for c in game.choices if c != game.current))


# --- new_game ---------------------------------------------------------------

def test_new_game_starts_at_0_with_every_flag_to_play():
    game = new_game(make_countries(5))
    assert game.score == 0
    assert game.current is None
    assert len(game.remaining) == game.total == 5


def test_new_game_does_not_change_the_original_list():
    # Play again reuses the same loaded list, so new_game must work on a copy.
    countries = make_countries(5)
    original = countries.copy()
    game = new_game(countries)
    next_country(game)
    assert countries == original


# --- scoring ----------------------------------------------------------------

def test_right_answer_adds_10_and_keeps_lives():
    game = new_game(make_countries(20))
    next_country(game)
    assert answer(game, game.current) is True
    assert game.score == 10
    assert game.lives == STARTING_LIVES


def test_wrong_answer_removes_5_points_and_1_life():
    game = new_game(make_countries(20))
    next_country(game)
    game.score = 20
    wrong = next(c for c in game.choices if c != game.current)
    assert answer(game, wrong) is False
    assert game.score == 15
    assert game.lives == STARTING_LIVES - 1


def test_score_never_goes_below_0():
    game = new_game(make_countries(5))
    game.score = 3  # less than 5: would become -2 without the floor
    answer_wrong(game)
    assert game.score == 0
    answer_wrong(game)  # already at 0: stays there
    assert game.score == 0


def test_no_lives_mode_still_loses_5_points():
    game = new_game(make_countries(5), unlimited_lives=True)
    game.score = 20
    answer_wrong(game)
    assert game.score == 15


# --- lives and game over ----------------------------------------------------

def test_game_not_over_with_1_life_left():
    game = new_game(make_countries(5))
    next_country(game)
    for _ in range(STARTING_LIVES - 1):
        answer_wrong(game)
    assert game.lives == 1
    assert not is_over(game)


def test_losing_every_life_ends_the_game_without_winning():
    game = new_game(make_countries(20))  # plenty of flags left when lives run out
    for _ in range(STARTING_LIVES):
        next_country(game)
        answer_wrong_once(game)
    assert game.lives == 0
    assert is_over(game)
    assert not is_won(game)


def test_losing_last_life_on_last_flag_is_not_a_win():
    # Edge case decided by Miguel: running out of lives wins over finishing the list.
    game = new_game(make_countries(STARTING_LIVES))
    for _ in range(STARTING_LIVES):
        next_country(game)
        answer_wrong_once(game)
    assert not game.remaining
    assert game.lives == 0
    assert is_over(game)
    assert not is_won(game)


# --- running out of countries -----------------------------------------------

def test_no_country_repeats_in_a_game():
    countries = make_countries(10)
    game = new_game(countries)
    shown = []
    while game.remaining:
        shown.append(next_country(game).code)
    assert len(shown) == len(set(shown))          # no duplicates
    assert set(shown) == {c.code for c in countries}  # every country shown


def test_next_country_returns_none_when_list_is_empty():
    game = new_game(make_countries(1))
    next_country(game)
    assert next_country(game) is None


def test_last_country_ends_game_only_after_it_is_answered():
    # is_over is checked AFTER an answer. With 2 countries, the game must not
    # end after the first answer, and must end after the second one.
    game = new_game(make_countries(2))

    next_country(game)
    answer_right_once(game)
    assert not is_over(game)  # one flag still to show
    assert not is_won(game)

    next_country(game)        # last flag now on screen
    answer_right_once(game)
    assert is_over(game)
    assert is_won(game)
    assert game.score == 20


def test_wrong_answers_still_win_while_lives_remain():
    game = new_game(make_countries(2))
    for _ in range(2):
        next_country(game)
        answer_wrong_once(game)
    assert is_over(game)
    assert is_won(game)


# --- "no lives" mode ----------------------------------------------------------

def test_no_lives_mode_never_ends_from_wrong_answers():
    # Many more wrong answers than the normal mode allows.
    game = new_game(make_countries(20), unlimited_lives=True)
    for _ in range(10):
        next_country(game)
        answer_wrong_once(game)
    assert game.lives is None
    assert not is_over(game)


def test_no_lives_mode_ends_and_wins_after_the_last_flag():
    game = new_game(make_countries(2), unlimited_lives=True)
    next_country(game)
    answer_wrong_once(game)
    assert not is_over(game)
    next_country(game)
    answer_wrong_once(game)
    assert is_over(game)
    assert is_won(game)


# --- choosing how many flags ----------------------------------------------------

def test_flag_count_keeps_only_that_many_flags():
    game = new_game(make_countries(10), unlimited_lives=True, flag_count=3)
    assert len(game.remaining) == 3
    assert game.total == 3


def test_flag_count_larger_than_the_list_uses_all_flags():
    game = new_game(make_countries(4), unlimited_lives=True, flag_count=100)
    assert game.total == 4


def test_flags_shown_counts_the_flag_on_screen():
    game = new_game(make_countries(5), flag_count=3)
    assert flags_shown(game) == 0
    next_country(game)
    assert flags_shown(game) == 1  # first flag is on screen
    next_country(game)
    next_country(game)
    assert flags_shown(game) == 3  # last flag on screen: 3/3


# --- starting lives by game length ------------------------------------------------

def test_lives_for_short_games():
    assert starting_lives(10) == 3
    assert starting_lives(25) == 3
    assert starting_lives(49) == 3  # just under the limit


def test_lives_for_long_games():
    assert starting_lives(50) == 5  # the limit itself is a long game
    assert starting_lives(100) == 5
    assert starting_lives(150) == 5


def test_new_game_uses_lives_for_its_flag_count():
    assert new_game(make_countries(60), flag_count=10).lives == 3
    assert new_game(make_countries(60), flag_count=50).lives == 5
    assert new_game(make_countries(60)).lives == 7  # "All"
    assert new_game(make_countries(60), unlimited_lives=True, flag_count=10).lives is None


# --- multiple choice ----------------------------------------------------------

def test_choices_have_the_correct_country_exactly_once():
    game = new_game(make_countries(20))
    next_country(game)
    assert len(game.choices) == CHOICES_COUNT
    assert game.choices.count(game.current) == 1


def test_choices_never_repeat():
    for _ in range(50):
        game = new_game(make_countries(20))
        next_country(game)
        codes = [c.code for c in game.choices]
        assert len(codes) == len(set(codes))


def test_choices_exist_on_the_last_flag():
    # The wrong answers come from all countries, not from `remaining`,
    # so the last flag of a short game still gets a full set of options.
    game = new_game(make_countries(20), flag_count=2)
    next_country(game)
    next_country(game)  # last flag: remaining is now empty
    assert not game.remaining
    assert len(game.choices) == CHOICES_COUNT


def test_correct_answer_lands_in_every_position():
    # The correct country's position is random, so over many draws it
    # should appear in each of the slots at least once.
    countries = make_countries(20)
    positions = set()
    for _ in range(200):
        choices = make_choices(countries[0], countries)
        positions.add(choices.index(countries[0]))
    assert positions == set(range(CHOICES_COUNT))


def test_fewer_countries_than_choices_still_works():
    countries = make_countries(2)
    choices = make_choices(countries[0], countries)
    assert len(choices) == 2
    assert countries[0] in choices


# --- capitals mode -------------------------------------------------------------

def make_capital_countries(n):
    countries = [
        Country(name=f"Country {i}", code=f"C{i}", capital=f"City {i}") for i in range(n)
    ]
    # Two countries share a capital, like Jamaica and Norfolk Island ("Kingston").
    countries.append(Country(name="Twin", code="TW", capital="City 0"))
    return countries


def test_capitals_mode_options_have_unique_capitals():
    countries = make_capital_countries(6)
    for _ in range(100):
        choices = make_choices(countries[0], countries, answer_field="capital")
        capitals = [c.capital for c in choices]
        assert len(capitals) == len(set(capitals))
        assert countries[0] in choices


def test_capitals_mode_skips_countries_without_a_capital():
    countries = make_capital_countries(3) + [Country(name="Nowhere", code="NW")]
    for _ in range(50):
        choices = make_choices(countries[0], countries, answer_field="capital")
        assert all(c.capital for c in choices)


def test_a_capitals_game_draws_its_options_by_capital():
    # The mode decides what tells the options apart: a Capitals game never shows
    # the same capital twice, even though "Twin" has a different name.
    for _ in range(50):
        game = new_game(make_capital_countries(6), mode="capitals")
        next_country(game)
        capitals = [c.capital for c in game.choices]
        assert len(capitals) == len(set(capitals))


# --- reviewing mistakes ---------------------------------------------------------------

def test_wrong_answer_is_remembered_with_what_was_picked():
    game = new_game(make_countries(20))
    next_country(game)
    asked = game.current
    wrong = next(c for c in game.choices if c != asked)
    answer(game, wrong)
    assert game.mistakes == [(asked, wrong, "flags")]


def test_right_answers_are_not_mistakes():
    game = new_game(make_countries(20))
    assert game.mistakes == []
    next_country(game)
    answer_right_once(game)
    assert game.mistakes == []


def test_mistakes_keep_their_order():
    game = new_game(make_countries(20), unlimited_lives=True)
    asked = []
    for _ in range(3):
        next_country(game)
        asked.append(game.current)
        answer_wrong_once(game)
    assert [m[0] for m in game.mistakes] == asked


# --- practice ------------------------------------------------------------------------

def test_practice_asks_each_question_in_its_own_mode():
    countries = make_capital_countries(6)
    questions = [("capitals", countries[0]), ("flags", countries[1]), ("match", countries[2])]
    game = new_practice(questions, countries)
    assert game.lives is None  # every mistake gets asked
    asked = {}
    while game.remaining:
        next_country(game)
        asked[game.current.code] = game.mode
        texts = [getattr(c, game.answer_field) for c in game.choices]
        assert len(texts) == len(set(texts))  # options told apart by that mode's field
        answer_wrong_once(game)
    assert asked == {"C0": "capitals", "C1": "flags", "C2": "match"}
    assert {mode for _, _, mode in game.mistakes} == {"capitals", "flags", "match"}
