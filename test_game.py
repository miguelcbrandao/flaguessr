# Tests for game.py. Run them with:  python -m pytest
# Each test sets up a small situation and checks one rule, especially at the
# edge where the rule kicks in (score floor, last life, last country).

from countries import Country
from game import (
    starting_lives, new_game, next_country, flags_shown, answer_right, answer_wrong, is_over,
    is_won, CHOICES_COUNT, make_choices, answer,
)

# new_game() without flag_count is the "All" option, so tests start with these lives.
STARTING_LIVES = starting_lives(None)


def make_countries(n):
    # Small fake lists keep tests fast and make the "last country" case easy to reach.
    return [Country(name=f"Country {i}", code=f"C{i}") for i in range(n)]


# --- new_game ---------------------------------------------------------------

def test_new_game_starts_with_score_0_and_7_lives_for_all_flags():
    game = new_game(make_countries(5))
    assert game.score == 0
    assert game.lives == 7
    assert game.current is None
    assert len(game.remaining) == 5


def test_new_game_does_not_change_the_original_list():
    # Play again reuses the same loaded list, so new_game must work on a copy.
    countries = make_countries(5)
    original = countries.copy()
    game = new_game(countries)
    next_country(game)
    assert countries == original


# --- scoring ----------------------------------------------------------------

def test_answer_right_adds_10():
    game = new_game(make_countries(5))
    answer_right(game)
    assert game.score == 10


def test_answer_wrong_removes_5_points_and_1_life():
    game = new_game(make_countries(5))
    game.score = 20
    answer_wrong(game)
    assert game.score == 15
    assert game.lives == STARTING_LIVES - 1


def test_score_never_goes_below_0():
    game = new_game(make_countries(5))
    game.score = 3  # less than 5: would become -2 without the floor
    answer_wrong(game)
    assert game.score == 0


def test_score_exactly_5_goes_to_0():
    game = new_game(make_countries(5))
    game.score = 5
    answer_wrong(game)
    assert game.score == 0


def test_wrong_answer_at_score_0_stays_0():
    game = new_game(make_countries(5))
    answer_wrong(game)
    assert game.score == 0


# --- lives and game over ----------------------------------------------------

def test_game_not_over_with_1_life_left():
    game = new_game(make_countries(5))
    next_country(game)
    for _ in range(STARTING_LIVES - 1):
        answer_wrong(game)
    assert game.lives == 1
    assert not is_over(game)


def test_game_over_when_lives_reach_0():
    game = new_game(make_countries(5))
    next_country(game)
    for _ in range(STARTING_LIVES):
        answer_wrong(game)
    assert game.lives == 0
    assert is_over(game)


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
    # The rule from the notes: is_over is checked AFTER an answer.
    # With 2 countries, the game must not end after the first answer,
    # and must end after the second one.
    game = new_game(make_countries(2))

    next_country(game)
    answer_right(game)
    assert not is_over(game)  # one flag still to show

    next_country(game)        # last flag now on screen
    answer_right(game)
    assert is_over(game)
    assert game.score == 20


# --- "no lives" mode ----------------------------------------------------------

def test_no_lives_mode_has_no_lives():
    game = new_game(make_countries(5), unlimited_lives=True)
    assert game.lives is None


def test_no_lives_mode_never_ends_from_wrong_answers():
    # Many more wrong answers than the normal mode allows.
    game = new_game(make_countries(20), unlimited_lives=True)
    for _ in range(10):
        next_country(game)
        answer_wrong(game)
    assert game.lives is None
    assert not is_over(game)


def test_no_lives_mode_still_loses_5_points():
    game = new_game(make_countries(5), unlimited_lives=True)
    game.score = 20
    answer_wrong(game)
    assert game.score == 15


def test_no_lives_mode_ends_after_last_flag_is_answered():
    game = new_game(make_countries(2), unlimited_lives=True)
    next_country(game)
    answer_wrong(game)
    assert not is_over(game)
    next_country(game)
    answer_wrong(game)
    assert is_over(game)


# --- choosing how many flags ----------------------------------------------------

def test_flag_count_keeps_only_that_many_flags():
    game = new_game(make_countries(10), unlimited_lives=True, flag_count=3)
    assert len(game.remaining) == 3
    assert game.total == 3


def test_flag_count_larger_than_the_list_uses_all_flags():
    game = new_game(make_countries(4), unlimited_lives=True, flag_count=100)
    assert game.total == 4


def test_flag_count_none_uses_all_flags():
    game = new_game(make_countries(7))
    assert game.total == 7


def test_flags_shown_counts_the_flag_on_screen():
    game = new_game(make_countries(5), flag_count=3)
    assert flags_shown(game) == 0
    next_country(game)
    assert flags_shown(game) == 1  # first flag is on screen
    next_country(game)
    next_country(game)
    assert flags_shown(game) == 3  # last flag on screen: 3/3


# --- winning -----------------------------------------------------------------

def test_not_won_while_flags_remain():
    game = new_game(make_countries(3))
    next_country(game)
    answer_right(game)
    assert not is_won(game)


def test_won_after_answering_every_flag():
    game = new_game(make_countries(2))
    for _ in range(2):
        next_country(game)
        answer_wrong(game)  # wrong answers are fine while lives remain
    assert is_over(game)
    assert is_won(game)


def test_losing_last_life_on_last_flag_is_not_a_win():
    # Edge case decided by Miguel: running out of lives wins over finishing the list.
    game = new_game(make_countries(STARTING_LIVES))
    for _ in range(STARTING_LIVES):
        next_country(game)
        answer_wrong(game)
    assert not game.remaining
    assert game.lives == 0
    assert is_over(game)
    assert not is_won(game)


def test_not_won_when_lives_run_out_early():
    game = new_game(make_countries(20))
    for _ in range(STARTING_LIVES):
        next_country(game)
        answer_wrong(game)
    assert is_over(game)
    assert not is_won(game)


def test_no_lives_mode_is_won_at_the_end():
    game = new_game(make_countries(3), unlimited_lives=True)
    for _ in range(3):
        next_country(game)
        answer_wrong(game)
    assert is_won(game)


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
    countries = make_countries(20)
    game = new_game(countries, flag_count=2)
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


def test_answer_with_correct_choice_adds_10():
    game = new_game(make_countries(20))
    next_country(game)
    assert answer(game, game.current) is True
    assert game.score == 10
    assert game.lives == STARTING_LIVES


def test_answer_with_wrong_choice_costs_a_life():
    game = new_game(make_countries(20))
    next_country(game)
    game.score = 20
    wrong = next(c for c in game.choices if c != game.current)
    assert answer(game, wrong) is False
    assert game.score == 15
    assert game.lives == STARTING_LIVES - 1


# --- capitals mode -------------------------------------------------------------

def make_capital_countries(n):
    return [Country(name=f"Country {i}", code=f"C{i}", capital=f"City {i}") for i in range(n)]


def test_capitals_mode_options_have_unique_capitals():
    # Two countries share a capital (like Jamaica and Norfolk Island, both
    # "Kingston"): the options must never show the same capital twice.
    countries = make_capital_countries(6)
    countries.append(Country(name="Twin", code="TW", capital="City 0"))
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


def test_new_game_passes_answer_field_to_choices():
    game = new_game(make_capital_countries(10), answer_field="capital")
    next_country(game)
    assert game.answer_field == "capital"
    assert game.current in game.choices


# --- starting lives by game length ------------------------------------------------

def test_lives_for_short_games():
    assert starting_lives(10) == 3
    assert starting_lives(25) == 3
    assert starting_lives(49) == 3  # just under the limit


def test_lives_for_long_games():
    assert starting_lives(50) == 5  # the limit itself is a long game
    assert starting_lives(100) == 5
    assert starting_lives(150) == 5


def test_lives_for_all_flags():
    assert starting_lives(None) == 7


def test_new_game_uses_lives_for_its_flag_count():
    assert new_game(make_countries(60), flag_count=10).lives == 3
    assert new_game(make_countries(60), flag_count=50).lives == 5
    assert new_game(make_countries(60)).lives == 7
    assert new_game(make_countries(60), unlimited_lives=True, flag_count=10).lives is None


# --- reviewing mistakes ---------------------------------------------------------------

def test_new_game_has_no_mistakes():
    assert new_game(make_countries(5)).mistakes == []


def test_wrong_answer_is_remembered_with_what_was_picked():
    game = new_game(make_countries(20))
    next_country(game)
    asked = game.current
    wrong = next(c for c in game.choices if c != asked)
    answer(game, wrong)
    assert game.mistakes == [(asked, wrong)]


def test_right_answers_are_not_mistakes():
    game = new_game(make_countries(20))
    next_country(game)
    answer(game, game.current)
    assert game.mistakes == []


def test_mistakes_keep_their_order():
    game = new_game(make_countries(20), unlimited_lives=True)
    asked = []
    for _ in range(3):
        next_country(game)
        asked.append(game.current)
        answer(game, next(c for c in game.choices if c != game.current))
    assert [m[0] for m in game.mistakes] == asked
