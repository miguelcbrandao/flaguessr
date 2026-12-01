from itertools import combinations

from records import KEY_PREFIX, best_of_mode, is_new_record, record_key, rush_record_key

REGIONS = (None, "Africa", "Americas", "Asia", "Europe", "Oceania")
TIER_MIXES = [set(c) for n in (1, 2, 3) for c in combinations((1, 2, 3), n)]


def test_first_positive_score_is_a_record():
    assert is_new_record(10, None)


def test_zero_is_never_a_record():
    assert not is_new_record(0, None)
    assert not is_new_record(0, 50)


def test_must_beat_the_record_not_tie_it():
    assert not is_new_record(50, 50)
    assert is_new_record(55, 50)
    assert not is_new_record(45, 50)


def test_every_setup_gets_its_own_key():
    keys = {
        record_key(mode, tiers, count, unlimited, region)
        for mode in ("flags", "capitals")
        for tiers in TIER_MIXES
        for region in REGIONS
        for count in (10, 25, 50, 100, None)
        for unlimited in (False, True)
    }
    assert len(keys) == 2 * 7 * 6 * 5 * 2
    assert all(key.startswith(KEY_PREFIX) for key in keys)


def test_old_level_records_keep_their_keys():
    assert record_key("flags", {1}, 25, False) == "best.flags.1.25.lives"
    assert record_key("flags", {1, 2}, 25, False) == "best.flags.2.25.lives"
    assert record_key("capitals", {3}, None, True) == "best.capitals.3.all.nolives"


def test_old_continent_records_keep_their_keys():
    assert record_key("flags", {1, 2, 3}, 25, False, "Europe") == "best.flags.europe.25.lives"


def test_new_mixes_get_new_keys():
    assert record_key("flags", {2}, 25, False) == "best.flags.t2.25.lives"
    assert record_key("flags", {1, 3}, 10, False) == "best.flags.t13.10.lives"
    assert record_key("flags", {1, 2}, 10, False, "Asia") == "best.flags.asia.t12.10.lives"


def test_tick_order_does_not_matter():
    assert record_key("flags", [3, 1], 10, False) == record_key("flags", {1, 3}, 10, False)


def test_best_of_mode_looks_only_at_that_mode():
    records = {
        record_key("flags", {1}, 10, False): 80,
        record_key("flags", {1, 2}, 50, True, "Europe"): 300,
        record_key("match", {1}, 10, False): 900,
    }
    assert best_of_mode(records, "flags") == 300
    assert best_of_mode(records, "capitals") is None


def test_time_rush_keys_are_apart_from_classic_and_per_duration():
    rush30 = rush_record_key("flags", {1, 2}, None, 30)
    rush60 = rush_record_key("flags", {1, 2}, None, 60)
    assert rush60 == "best.flags.2.rush60"
    assert rush30 != rush60
    classic = {record_key("flags", {1, 2}, count, lives)
               for count in (10, 20, 50, None) for lives in (False, True)}
    assert rush60 not in classic
    assert rush_record_key("flags", {1, 2, 3}, "Europe", 90) == "best.flags.europe.rush90"
