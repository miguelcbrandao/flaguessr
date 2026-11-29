from datetime import date

from countries import load_countries, with_capitals
from daily import (
    QUESTIONS, TIERS_PER_MODE, daily_questions, decode_days, encode_days, grid, next_streak,
    shown_streak, week,
)
from game import MODES

COUNTRIES = load_countries()
POOLS = {"flags": COUNTRIES, "capitals": with_capitals(COUNTRIES), "match": COUNTRIES}
DAY = date(2026, 11, 29)


def test_a_day_always_draws_the_same_questions():
    assert daily_questions(DAY, POOLS) == daily_questions(DAY, POOLS)
    assert daily_questions(DAY, POOLS) != daily_questions(date(2026, 11, 30), POOLS)


def test_the_language_does_not_change_the_challenge():
    portuguese = load_countries("pt")
    pools = {"flags": portuguese, "capitals": with_capitals(portuguese), "match": portuguese}
    codes = [(mode, c.code) for mode, c in daily_questions(DAY, pools)]
    assert codes == [(mode, c.code) for mode, c in daily_questions(DAY, POOLS)]


def test_every_mode_gets_one_easy_two_medium_one_hard():
    questions = daily_questions(DAY, POOLS)
    assert len(questions) == QUESTIONS
    assert len({c.code for _, c in questions}) == QUESTIONS
    for mode in MODES:
        tiers = sorted(c.tier for m, c in questions if m == mode)
        assert tiers == sorted(TIERS_PER_MODE)
    assert all(c.capital for m, c in questions if m == "capitals")


def test_streak_grows_on_consecutive_days_and_restarts_after_a_gap():
    yesterday, today = date(2026, 11, 28), DAY
    assert next_streak(None, 0, today) == 1
    assert next_streak(yesterday, 4, today) == 5
    assert next_streak(today, 5, today) == 5
    assert next_streak(date(2026, 11, 26), 4, today) == 1


def test_streak_is_shown_until_a_whole_day_is_missed():
    assert shown_streak(date(2026, 11, 28), 4, DAY) == 4
    assert shown_streak(date(2026, 11, 27), 4, DAY) == 0


def test_grid_marks_right_wrong_and_unanswered():
    assert grid([True, False], total=4) == "🟩🟥⬜⬜"


def test_the_week_starts_on_monday():
    days = week(DAY)  # a Sunday
    assert days[0] == date(2026, 11, 23) and days[-1] == DAY
    assert week(date(2026, 11, 23)) == days


def test_only_this_weeks_days_are_kept():
    played = {date(2026, 11, 22), date(2026, 11, 23), DAY}
    assert decode_days(encode_days(played, DAY)) == {date(2026, 11, 23), DAY}
    assert decode_days(None) == set()
