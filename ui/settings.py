"""The choices that define one game, picked on a setup screen."""

from dataclasses import dataclass

from i18n import t
from records import record_key

# Practicing earlier mistakes, of every mode at once: not a mode of its own (it has
# no setup, records or progress), but it runs on the same game screen.
PRACTICE = "practice"
FLAG_COUNT_OPTIONS = [10, 25, 50, 100, None]  # how many flags (None = all)
# One difficulty per tier (countries.py); the names are keys for i18n.t ("difficulty.easy").
TIER_NAMES = {1: "easy", 2: "medium", 3: "hard"}
QUICK_COUNT = 10  # how many flags the Quick game asks


@dataclass(frozen=True)
class GameSettings:
    mode: str  # one of game.MODES, or PRACTICE
    tiers: frozenset[int]  # the ticked difficulties, e.g. {1, 2} = Easy + Medium
    flag_count: int | None  # None = all countries of the chosen tiers and continent
    unlimited_lives: bool
    region: str | None = None  # a continent (countries.REGION_NAMES); None = all

    @property
    def record_key(self) -> str:
        """Where this setup's high score is stored (see records.py)."""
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


# The settings of a practice game: no lives, so every mistake gets asked.
PRACTICE_SETTINGS = GameSettings(PRACTICE, frozenset(), None, True)
