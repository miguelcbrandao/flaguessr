# Tests for records.py.

from itertools import combinations

from records import KEY_PREFIX, is_new_record, record_key

REGIONS = (None, "Africa", "Americas", "Asia", "Europe", "Oceania")
# Every way to tick the three difficulties (at least one): 7 mixes.
TIER_MIXES = [set(c) for n in (1, 2, 3) for c in combinations((1, 2, 3), n)]


def test_first_positive_score_is_a_record():
    assert is_new_record(10, None)


def test_zero_is_never_a_record():
    assert not is_new_record(0, None)
    assert not is_new_record(0, 50)


def test_must_beat_the_record_not_tie_it():
    assert not is_new_record(50, 50)  # a tie is not a new record
    assert is_new_record(55, 50)
    assert not is_new_record(45, 50)


# --- keys --------------------------------------------------------------------------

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
    # The old levels were these exact mixes: their saved records must still count.
    assert record_key("flags", {1}, 25, False) == "best.flags.1.25.lives"         # Easy
    assert record_key("flags", {1, 2}, 25, False) == "best.flags.2.25.lives"      # Medium
    assert record_key("capitals", {3}, None, True) == "best.capitals.3.all.nolives"  # Hard


def test_old_continent_records_keep_their_keys():
    # Old continents used every tier.
    assert record_key("flags", {1, 2, 3}, 25, False, "Europe") == "best.flags.europe.25.lives"


def test_new_mixes_get_new_keys():
    assert record_key("flags", {2}, 25, False) == "best.flags.t2.25.lives"
    assert record_key("flags", {1, 3}, 10, False) == "best.flags.t13.10.lives"
    assert record_key("flags", {1, 2}, 10, False, "Asia") == "best.flags.asia.t12.10.lives"


def test_tick_order_does_not_matter():
    assert record_key("flags", [3, 1], 10, False) == record_key("flags", {1, 3}, 10, False)
