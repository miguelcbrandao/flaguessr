from countries import REGION_NAMES, Country

KEY_PREFIX = "progress."
MISTAKES_PREFIX = "mistakes."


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
    """(known, total) for the world (key None) and each continent."""
    groups = {None: countries}
    for region in REGION_NAMES:
        groups[region] = [c for c in countries if c.region == region]
    return {
        region: (sum(c.code in known for c in group), len(group))
        for region, group in groups.items()
    }
