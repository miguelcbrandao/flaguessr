"""High scores: one record per game setup (mode, level, flag count, lives).

Pure logic only. Reading and writing the device's storage happens in main.py;
this module just decides the key each setup is saved under and when a score
beats a record.
"""

KEY_PREFIX = "best."


def record_key(mode: str, level: int, flag_count: int | None, unlimited_lives: bool) -> str:
    """The storage key of one setup's record, e.g. "best.flags.3.25.lives".

    Every setup gets its own key, because their scores can't be compared:
    10 flags score at most 100 points, the "All" option far more.
    """
    count = "all" if flag_count is None else str(flag_count)
    lives = "nolives" if unlimited_lives else "lives"
    return f"{KEY_PREFIX}{mode}.{level}.{count}.{lives}"


def is_new_record(score: int, best: int | None) -> bool:
    """A score beats the record if there is none yet or it's strictly higher.

    A score of 0 never sets a record: it would only show "Best: 0".
    """
    if score <= 0:
        return False
    return best is None or score > best
