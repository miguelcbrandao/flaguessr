from datetime import date, timedelta

from review import (
    ASK_INTERVAL, GOOD_DAILY_RIGHT, GOOD_DAILY_STREAK, MAX_ASKS, MIN_GAMES,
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


def test_a_good_daily_is_enough_right_answers_or_a_streak():
    right = [True] * GOOD_DAILY_RIGHT + [False] * (12 - GOOD_DAILY_RIGHT)
    one_short = [True] * (GOOD_DAILY_RIGHT - 1) + [False] * (13 - GOOD_DAILY_RIGHT)
    assert good_daily(right, 1)
    assert not good_daily(one_short, GOOD_DAILY_STREAK - 1)
    assert good_daily(one_short, GOOD_DAILY_STREAK)
