"""High scores: one record per game setup (mode, difficulties, continent, flag count, lives).

Pure logic only. Reading and writing the device's storage happens in
ui/record_store.py; this module just decides the key each setup is saved under
and when a score beats a record.
"""

KEY_PREFIX = "best."

# Before difficulties could be mixed, there were three levels: Easy = tier 1,
# Medium = tiers 1 + 2, Hard = tier 3. Those exact mixes keep their old key part,
# so records saved by older versions still count.
OLD_LEVEL_KEYS = {frozenset({1}): "1", frozenset({1, 2}): "2", frozenset({3}): "3"}
ALL_TIERS = frozenset({1, 2, 3})


def tiers_part(tiers) -> str:
    """The key part for a mix of tiers: "t13" for Easy + Hard."""
    return "t" + "".join(str(tier) for tier in sorted(tiers))


def record_key(
    mode: str, tiers, flag_count: int | None, unlimited_lives: bool,
    region: str | None = None,
) -> str:
    """The storage key of one setup's record, e.g. "best.flags.3.25.lives".

    Every setup gets its own key, because their scores can't be compared:
    10 flags score at most 100 points, the "All" option far more.

    Old keys are kept wherever an old setup is the same game:
    - no continent and an old level's mix: "best.flags.2.25.lives" (Easy + Medium);
    - a continent with every tier (old continents ignored the level):
      "best.flags.europe.25.lives".
    Other mixes get a "t" part: "best.flags.t13.25.lives", "best.flags.europe.t12.25.lives".
    """
    tiers = frozenset(tiers)
    if region is None:
        group = OLD_LEVEL_KEYS.get(tiers) or tiers_part(tiers)
    elif tiers == ALL_TIERS:
        group = region.lower()
    else:
        group = f"{region.lower()}.{tiers_part(tiers)}"
    count = "all" if flag_count is None else str(flag_count)
    lives = "nolives" if unlimited_lives else "lives"
    return f"{KEY_PREFIX}{mode}.{group}.{count}.{lives}"


def is_new_record(score: int, best: int | None) -> bool:
    """A score beats the record if there is none yet or it's strictly higher.

    A score of 0 never sets a record: it would only show "Best: 0".
    """
    if score <= 0:
        return False
    return best is None or score > best
