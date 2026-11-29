"""The choices that define one game, picked on a setup screen."""

from dataclasses import dataclass

from records import record_key

MODES = ("flags", "capitals")  # "flags": guess the country; "capitals": guess its capital
FLAG_COUNT_OPTIONS = [10, 25, 50, 100, None]  # how many flags (None = all)
LEVEL_LABELS = {1: "Easy", 2: "Medium", 3: "Hard"}  # tiers per level: countries.py


@dataclass(frozen=True)
class GameSettings:
    mode: str  # one of MODES
    level: int  # 1, 2 or 3
    flag_count: int | None  # None = all countries of the level
    unlimited_lives: bool
    region: str | None = None  # a continent (countries.REGION_NAMES); None = all

    @property
    def record_key(self) -> str:
        """Where this setup's high score is stored (see records.py)."""
        return record_key(
            self.mode, self.level, self.flag_count, self.unlimited_lives, self.region
        )
