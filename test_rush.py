from countries import Country
from game import answer
from rush import (
    DEFAULT_DURATION, DURATIONS, PENALTY, POINTS_PER_RIGHT, SHOWN_RESULTS, Clock, correct,
    is_up, mistakes, new_rush, next_rush_country, penalize, score, shown_results, tick,
)


def make_countries(n):
    return [Country(name=f"Country {i}", code=f"C{i}") for i in range(n)]


def test_default_duration_is_one_of_the_choices():
    assert DEFAULT_DURATION in DURATIONS


def test_the_clock_ends_exactly_at_zero():
    clock = Clock(30)
    tick(clock, 29.9)
    assert not is_up(clock)
    tick(clock, 0.1)
    assert is_up(clock) and clock.left == 0


def test_a_mistake_costs_the_penalty_but_never_goes_below_zero():
    clock = Clock(30)
    penalize(clock)
    assert clock.left == 30 - PENALTY
    tick(clock, clock.left - 2)  # 2 seconds left
    penalize(clock)
    assert clock.left == 0 and is_up(clock)


def test_a_round_asks_every_country_once():
    countries = make_countries(6)
    game = new_rush(countries, "flags")
    asked = [next_rush_country(game).code for _ in countries]
    assert sorted(asked) == sorted(c.code for c in countries)


def test_a_new_round_never_starts_with_the_country_just_asked():
    countries = make_countries(3)
    game = new_rush(countries, "flags")
    for _ in range(200):
        before = next_rush_country(game)
        if not game.remaining:  # the next draw starts a new round
            assert next_rush_country(game) != before


def test_right_answers_score_points_and_mistakes_cost_none():
    countries = make_countries(10)
    game = new_rush(countries, "flags")
    for right in (True, False, True, True, False):
        next_rush_country(game)
        wrong = next(c for c in game.choices if c != game.current)
        answer(game, game.current if right else wrong)
    assert correct(game) == 3 and mistakes(game) == 2
    assert score(game) == 3 * POINTS_PER_RIGHT  # the 2 mistakes take nothing off


def test_the_grid_shows_only_the_last_answers():
    game = new_rush(make_countries(5), "flags")
    game.results = [False] + [True] * SHOWN_RESULTS
    assert shown_results(game) == [True] * SHOWN_RESULTS
