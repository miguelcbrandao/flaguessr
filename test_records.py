# Tests for records.py.

from records import KEY_PREFIX, record_key, is_new_record


def test_every_setup_gets_its_own_key():
    keys = {
        record_key(mode, level, count, unlimited)
        for mode in ("flags", "capitals")
        for level in (1, 2, 3)
        for count in (10, 25, 50, 100, None)
        for unlimited in (False, True)
    }
    assert len(keys) == 60  # 2 modes x 3 levels x 5 counts x 2 lives options
    assert all(key.startswith(KEY_PREFIX) for key in keys)


def test_key_format():
    assert record_key("flags", 3, 25, False) == "best.flags.3.25.lives"
    assert record_key("capitals", 1, None, True) == "best.capitals.1.all.nolives"


def test_first_positive_score_is_a_record():
    assert is_new_record(10, None)


def test_zero_is_never_a_record():
    assert not is_new_record(0, None)
    assert not is_new_record(0, 50)


def test_must_beat_the_record_not_tie_it():
    assert not is_new_record(50, 50)  # a tie is not a new record
    assert is_new_record(55, 50)
    assert not is_new_record(45, 50)



def test_keys_without_a_continent_did_not_change():
    # Records saved before continents existed must keep counting.
    assert record_key("flags", 3, 25, False, None) == "best.flags.3.25.lives"


def test_a_continent_replaces_the_level_in_the_key():
    assert record_key("flags", 1, 25, False, "Europe") == "best.flags.europe.25.lives"
    # The level doesn't matter once a continent is chosen.
    assert record_key("flags", 3, 25, False, "Europe") == record_key("flags", 1, 25, False, "Europe")


def test_continent_keys_are_all_different():
    keys = {
        record_key(mode, 1, count, unlimited, region)
        for mode in ("flags", "capitals")
        for region in ("Africa", "Americas", "Asia", "Europe", "Oceania")
        for count in (10, 25, 50, 100, None)
        for unlimited in (False, True)
    }
    assert len(keys) == 100
