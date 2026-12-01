"""The choices that define one game, picked on a setup screen."""

from dataclasses import dataclass

from i18n import t
from records import record_key, rush_record_key

PRACTICE = "practice"
DAILY = "daily"
FLAG_COUNT_OPTIONS = [10, 20, 50, None]
TIER_NAMES = {1: "easy", 2: "medium", 3: "hard"}
DEFAULT_COUNT = 10


@dataclass(frozen=True)
class GameSettings:
    mode: str
    tiers: frozenset[int]
    flag_count: int | None
    unlimited_lives: bool
    region: str | None = None
    rush: int | None = None  # Time Rush seconds; None = Classic

    @property
    def record_key(self) -> str:
        """Where this setup's high score is stored (see records.py)."""
        if self.rush:
            return rush_record_key(self.mode, self.tiers, self.region, self.rush)
        return record_key(
            self.mode, self.tiers, self.flag_count, self.unlimited_lives, self.region
        )

    @property
    def label(self) -> str:
        """What was chosen, for the screens: "Europe · Easy + Medium"."""
        return f"{region_label(self.region)} · {tiers_label(self.tiers)}"


def tier_label(tier: int) -> str:
    return t(f"difficulty.{TIER_NAMES[tier]}")


def tiers_label(tiers) -> str:
    """The ticked difficulties on screen: "Easy + Medium"."""
    return " + ".join(tier_label(tier) for tier in sorted(tiers))


def region_label(region: str | None) -> str:
    """A continent's name on screen (None = the whole world)."""
    return t("region.world") if region is None else t(f"region.{region}")


PRACTICE_SETTINGS = GameSettings(PRACTICE, frozenset(), None, True)

DAILY_SETTINGS = GameSettings(DAILY, frozenset(), None, True)
