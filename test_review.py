from datetime import date, timedelta

from review import (
    ASK_INTERVAL, GOOD_DAILY_SOLVES, GOOD_DAILY_TRIES, MAX_ASKS, MIN_GAMES,
    beat_previous_record, good_daily, may_ask,
)

TODAY = date(2026, 12, 1)


def test_asks_only_after_enough_finished_games():
    assert not may_ask(MIN_GAMES - 1, 0, None, TODAY)
    assert may_ask(MIN_GAMES, 0, None, TODAY)


def test_waits_the_whole_interval_between_asks():
    assert not may_ask(MIN_GAMES, 1, TODAY - ASK_INTERVAL + timedelta(days=1), TODAY)
    assert may_ask(MIN_GAMES, 1, TODAY - ASK_INTERVAL, TODAY)


def test_stops_after_the_last_allowed_ask():
    long_ago = TODAY - 10 * ASK_INTERVAL
    assert may_ask(MIN_GAMES, MAX_ASKS - 1, long_ago, TODAY)
    assert not may_ask(MIN_GAMES, MAX_ASKS, long_ago, TODAY)


def test_only_a_win_that_beats_an_earlier_record_counts():
    assert beat_previous_record(True, 100, 110)
    assert not beat_previous_record(True, 100, 100)  # a tie isn't a new record
    assert not beat_previous_record(True, None, 110)  # the first record
    assert not beat_previous_record(False, 100, 110)  # a lost game


def test_a_good_daily_is_a_quick_solve_after_the_first_solved_day():
    assert good_daily(GOOD_DAILY_TRIES, GOOD_DAILY_SOLVES, False)
    assert not good_daily(GOOD_DAILY_TRIES + 1, GOOD_DAILY_SOLVES, False)
    assert not good_daily(1, GOOD_DAILY_SOLVES - 1, False)  # the first solved day
    assert not good_daily(None, GOOD_DAILY_SOLVES, False)  # not solved


def test_the_daily_moment_asks_only_once():
    assert not good_daily(1, GOOD_DAILY_SOLVES + 5, True)
