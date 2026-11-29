# Tests for progress.py.

from countries import Country, REGION_NAMES
from progress import KEY_PREFIX, MISTAKES_PREFIX, decode, encode, region_progress


def test_progress_and_mistakes_are_stored_apart():
    assert KEY_PREFIX != MISTAKES_PREFIX


def test_encode_and_decode_give_back_the_same_codes():
    codes = {"BR", "FR", "JP"}
    assert decode(encode(codes)) == codes


def test_nothing_stored_means_nothing_known():
    assert decode(None) == set()
    assert decode("") == set()
    assert decode(encode(set())) == set()


def test_counts_per_continent_and_world():
    countries = [
        Country("Brazil", "BR", region="Americas"),
        Country("Chile", "CL", region="Americas"),
        Country("France", "FR", region="Europe"),
    ]
    counts = region_progress(countries, {"BR", "FR"})
    assert counts[None] == (2, 3)  # the world
    assert counts["Americas"] == (1, 2)
    assert counts["Europe"] == (1, 1)
    assert counts["Asia"] == (0, 0)  # no countries: zero, not an error
    assert set(counts) == {None, *REGION_NAMES}


def test_codes_from_another_mode_or_unknown_do_not_count():
    countries = [Country("Brazil", "BR", region="Americas")]
    assert region_progress(countries, {"XX"})[None] == (0, 1)
