import json
from datetime import date, datetime, timedelta

import pytest

from daily import (
    DIRECTIONS, LAUNCH, MAX_SUGGESTIONS, MAX_TRIES, POINTS, Stats, add_result, answer_of,
    day_index, format_km, hints, highlight, is_finished, load_daily_countries, load_schedule,
    points, search, share_text, shown_streak, solved_on, time_to_next, todays_guesses,
)

COUNTRIES = load_daily_countries()
ALL = list(COUNTRIES.values())
SCHEDULE = load_schedule()
TIERS = json.load(open("assets/difficulty.json", encoding="utf-8"))
ARROW = dict(zip(("↑", "↗", "→", "↘", "↓", "↙", "←", "↖"), DIRECTIONS))


def codes(found):
    return [c.code for c in found]


# ---------- Data ----------

def test_the_guessable_countries_are_the_un_members_plus_vatican_and_palestine():
    assert len(COUNTRIES) == 195
    assert {"VA", "PS"} <= set(COUNTRIES)
    assert not {"XK", "TW", "HK", "PR", "GU", "BV"} & set(COUNTRIES)


def test_every_country_has_what_the_hints_need():
    for c in ALL:
        assert c.names["en"] and c.names["pt"] and c.languages, c.code
        assert c.continent in ("Africa", "Americas", "Asia", "Europe", "Oceania")
        assert c.borders <= set(COUNTRIES), c.code
        assert -90 <= c.lat <= 90 and -180 <= c.lon <= 180


def test_borders_go_both_ways():
    for c in ALL:
        for other in c.borders:
            assert c.code in COUNTRIES[other].borders, (c.code, other)


# ---------- Search ----------

def test_search_ignores_accents_case_and_punctuation():
    assert codes(search("COLOMBIA", ALL, "pt", set()))[0] == "CO"  # Colômbia
    assert "CI" in codes(search("cote d ivoire", ALL, "en", set()))  # alias Cote d'Ivoire
    assert "GW" in codes(search("guine bissau", ALL, "pt", set()))


def test_search_finds_the_start_of_any_word_and_aliases():
    assert "ZA" in codes(search("sul", ALL, "pt", set()))  # África do Sul
    assert "US" in codes(search("eua", ALL, "pt", set()))
    assert "NL" in codes(search("holanda", ALL, "pt", set()))
    assert "US" in codes(search("usa", ALL, "en", set()))
    assert "ER" not in codes(search("ritr", ALL, "en", set()))  # inside a word doesn't count


def test_names_starting_with_the_text_come_before_other_words():
    found = codes(search("guin", ALL, "pt", set()))
    assert found[:3] == ["GN", "GW", "GQ"]  # Guiné, Guiné-Bissau, Guiné Equatorial
    assert "PG" in found  # Papua-Nova Guiné, after them


def test_search_leaves_out_guessed_countries_and_stops_at_the_limit():
    assert "BR" not in codes(search("bra", ALL, "pt", {"BR"}))
    assert len(search("a", ALL, "en", set())) == MAX_SUGGESTIONS
    assert search("   ", ALL, "en", set()) == []


def test_the_typed_part_is_highlighted_in_the_name():
    assert highlight("Colômbia", "colo") == ("", "Colô", "mbia")
    assert highlight("África do Sul", "sul") == ("África do ", "Sul", "")
    assert highlight("Estados Unidos", "eua") == ("", "", "Estados Unidos")


# ---------- Hints ----------

@pytest.mark.parametrize("code, km, arrow", [
    ("FR", 10250, "↙"), ("BR", 3170, "←"), ("MX", 4260, "↘"), ("CO", 1880, "↓"),
    ("CR", 2560, "↓"), ("CG", 10160, "←"), ("KR", 16310, "→"),
])
def test_distance_and_direction_to_peru(code, km, arrow):
    h = hints(COUNTRIES[code], COUNTRIES["PE"])
    assert h.km == km
    assert DIRECTIONS[h.direction] == ARROW[arrow]


def test_the_yes_no_hints():
    brazil, peru, portugal = COUNTRIES["BR"], COUNTRIES["PE"], COUNTRIES["PT"]
    assert hints(brazil, peru).same_continent and hints(brazil, peru).borders
    assert not hints(brazil, peru).shares_language  # Portuguese vs Spanish/Quechua/Aymara
    assert hints(portugal, brazil).shares_language
    assert not hints(portugal, brazil).same_continent and not hints(portugal, brazil).borders


def test_the_right_country_is_marked_correct():
    assert hints(COUNTRIES["PE"], COUNTRIES["PE"]).correct


def test_distances_are_written_in_the_app_language():
    assert format_km(1890, ".") == "1.890 km"
    assert format_km(1890, ",") == "1,890 km"
    assert format_km(980, ".") == "980 km"


# ---------- Schedule ----------

def test_a_date_always_gives_the_same_country():
    day = day_index(date(2027, 3, 14))
    assert answer_of(day, SCHEDULE) == answer_of(day_index(date(2027, 3, 14)), load_schedule())
    assert day_index(LAUNCH) == 0 and day_index(LAUNCH + timedelta(days=1)) == 1
    assert day_index(LAUNCH - timedelta(days=3)) == 0


def test_no_country_repeats_within_a_cycle():
    answers = [c for c in COUNTRIES if TIERS.get(c, 3) in (1, 2)]
    size = len(answers)
    assert len(SCHEDULE) >= 3 * 365
    for start in range(0, len(SCHEDULE) - size + 1, size):
        assert sorted(SCHEDULE[start:start + size]) == sorted(answers)


def test_every_answer_can_be_guessed():
    assert set(SCHEDULE) <= set(COUNTRIES)


def test_the_next_country_comes_at_local_midnight():
    assert time_to_next(datetime(2026, 12, 2, 23, 59, 30)) == timedelta(seconds=30)


# ---------- One day ----------

def test_points_go_down_with_each_try():
    assert [points(t) for t in range(1, MAX_TRIES + 1)] == list(POINTS)
    assert points(1) == 1000 and points(MAX_TRIES) == 50 and points(None) == 0


def test_the_game_ends_on_the_answer_or_after_the_last_try():
    wrong = [c for c in SCHEDULE[:20] if c != "PE"][:MAX_TRIES]
    assert not is_finished(wrong[:MAX_TRIES - 1], "PE")
    assert is_finished(wrong, "PE") and solved_on(wrong, "PE") is None
    assert is_finished(["BR", "PE"], "PE") and solved_on(["BR", "PE"], "PE") == 2


def test_progress_comes_back_on_the_same_day_only():
    assert todays_guesses(5, ["BR", "CO"], 5) == ["BR", "CO"]
    assert todays_guesses(5, ["BR", "CO"], 6) == []
    assert todays_guesses(None, [], 0) == []


def test_sharing_never_shows_the_country():
    text = share_text(122, ["FR", "BR", "PE"], "PE", COUNTRIES)
    assert text.splitlines() == ["Flaguessr #123 · 3/10", "🟥🟥🟥↙️", "🟩🟩🟥⬅️", "🟩🟩🟩🎯"]
    assert "Peru" not in text
    assert share_text(0, ["BR"], "PE", COUNTRIES).startswith("Flaguessr #1 · X/10")


# ---------- Streak ----------

def test_a_solve_on_the_next_day_grows_the_streak():
    stats = add_result(add_result(Stats(), 10, 3), 11, 5)
    assert stats.streak == 2 and stats.best_streak == 2 and stats.played == 2
    assert stats.solves[2] == 1 and stats.solves[4] == 1


def test_a_failed_day_resets_the_streak_but_keeps_the_best():
    stats = add_result(add_result(add_result(Stats(), 10, 3), 11, 5), 12, None)
    assert stats.streak == 0 and stats.best_streak == 2 and stats.solves[MAX_TRIES] == 1


def test_a_skipped_day_resets_the_streak():
    stats = add_result(Stats(), 10, 3)
    assert shown_streak(stats, 11) == 1
    assert shown_streak(stats, 12) == 0  # day 11 went by without a solve
    assert add_result(stats, 12, 2).streak == 1


def test_a_day_counts_only_once():
    stats = add_result(Stats(), 10, 3)
    assert add_result(stats, 10, 1) == stats
