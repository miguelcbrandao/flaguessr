KEY_PREFIX = "best."

OLD_LEVEL_KEYS = {frozenset({1}): "1", frozenset({1, 2}): "2", frozenset({3}): "3"}
ALL_TIERS = frozenset({1, 2, 3})


def tiers_part(tiers) -> str:
    """The key part for a mix of tiers: "t13" for Easy + Hard."""
    return "t" + "".join(str(tier) for tier in sorted(tiers))


def record_key(
    mode: str, tiers, flag_count: int | None, unlimited_lives: bool,
    region: str | None = None,
) -> str:
    """Old keys are kept: an old level's mix without a continent, or a continent with every tier."""
    count = "all" if flag_count is None else str(flag_count)
    lives = "nolives" if unlimited_lives else "lives"
    return f"{KEY_PREFIX}{mode}.{group_part(tiers, region)}.{count}.{lives}"


def rush_record_key(mode: str, tiers, region: str | None, duration: int) -> str:
    """Time Rush, apart from Classic and per duration: "best.flags.2.rush60"."""
    return f"{KEY_PREFIX}{mode}.{group_part(tiers, region)}.rush{duration}"


def group_part(tiers, region: str | None) -> str:
    tiers = frozenset(tiers)
    if region is None:
        return OLD_LEVEL_KEYS.get(tiers) or tiers_part(tiers)
    if tiers == ALL_TIERS:
        return region.lower()
    return f"{region.lower()}.{tiers_part(tiers)}"


def best_of_mode(records: dict[str, int], mode: str) -> int | None:
    """The highest record among every setup of `mode`."""
    prefix = f"{KEY_PREFIX}{mode}."
    scores = [score for key, score in records.items() if key.startswith(prefix)]
    return max(scores, default=None)


def is_new_record(score: int, best: int | None) -> bool:
    """A score of 0 never sets a record."""
    if score <= 0:
        return False
    return best is None or score > best
