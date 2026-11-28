# Tests for game.py. Run them with:  python -m pytest
# Each test sets up a small situation and checks one rule, especially at the
# edge where the rule kicks in (score floor, last life, last country).

from countries import Country
from game import new_game, next_country, answer_right, answer_wrong, is_over


def make_countries(n):
    # Small fake lists keep tests fast and make the "last country" case easy to reach.
    return [Country(name=f"Country {i}", code=f"C{i}") for i in range(n)]


# --- new_game ---------------------------------------------------------------

def test_new_game_starts_with_score_0_and_3_lives():
    game = new_game(make_countries(5))
    assert game.score == 0
    assert game.lives == 3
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
    assert game.lives == 2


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
    answer_wrong(game)
    answer_wrong(game)
    assert game.lives == 1
    assert not is_over(game)


def test_game_over_when_lives_reach_0():
    game = new_game(make_countries(5))
    next_country(game)
    for _ in range(3):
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
