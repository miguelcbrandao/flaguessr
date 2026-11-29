"""The choices that define one game, picked on a setup screen."""

from dataclasses import dataclass

from records import record_key

MODES = ("flags", "capitals")  # "flags": guess the country; "capitals": guess its capital
FLAG_COUNT_OPTIONS = [10, 25, 50, 100, None]  # how many flags (None = all)
TIER_LABELS = {1: "Easy", 2: "Medium", 3: "Hard"}  # one difficulty per tier (countries.py)
QUICK_COUNT = 10  # how many flags the Quick game asks


@dataclass(frozen=True)
class GameSettings:
    mode: str  # one of MODES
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
        difficulties = " + ".join(TIER_LABELS[tier] for tier in sorted(self.tiers))
        return f"{self.region or 'World'} · {difficulties}"
