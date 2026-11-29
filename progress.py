"""Progress: which flags the player has guessed right at least once, per mode.

Pure logic only, like records.py. Storing it on the device happens in
ui/progress_store.py.
"""

from countries import REGION_NAMES, Country

KEY_PREFIX = "progress."


def progress_key(mode: str) -> str:
    """Where one mode's progress is stored, e.g. "progress.flags"."""
    return KEY_PREFIX + mode


def encode(codes: set[str]) -> str:
    """The known country codes as one text, "BR,FR,JP", the way they are stored."""
    return ",".join(sorted(codes))


def decode(text: str | None) -> set[str]:
    """The opposite of encode(). Nothing stored yet means nothing known."""
    if not text:
        return set()
    return set(text.split(","))


def region_progress(
    countries: list[Country], known: set[str]
) -> dict[str | None, tuple[int, int]]:
    """(known, total) for the whole world (key None) and for each continent.

    `countries` are the ones the mode can ask about, so Capitals mode counts
    only countries with a capital."""
    groups = {None: countries}
    for region in REGION_NAMES:
        groups[region] = [c for c in countries if c.region == region]
    return {
        region: (sum(c.code in known for c in group), len(group))
        for region, group in groups.items()
    }
