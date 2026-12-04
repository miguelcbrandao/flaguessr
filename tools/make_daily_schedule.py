"""Builds or extends assets/daily_schedule.json: one answer per day of the daily challenge.

Each cycle is a new shuffle of every possible answer, so a country only comes back
after all the others. Days already in the file never change: a new run only adds
whole cycles at the end (with the answer list as it is then).

    python tools/make_daily_schedule.py
"""

import json
import random
from pathlib import Path

ROOT = Path(__file__).parent.parent
SCHEDULE_FILE = ROOT / "app" / "src" / "main" / "assets" / "daily_schedule.json"
SEED = "flaguessr-daily"
MIN_DAYS = 3 * 366


def possible_answers():
    """Tiers 1 and 2 that can also be guessed (Guam, Hong Kong... can't)."""
    tiers = json.load(open(ROOT / "app" / "src" / "main" / "assets" / "difficulty.json", encoding="utf-8"))
    data = json.load(open(ROOT / "app" / "src" / "main" / "assets" / "daily_countries.json", encoding="utf-8"))
    return sorted(c["code"] for c in data["countries"] if tiers.get(c["code"], 3) in (1, 2))


def new_cycle(answers, index, last):
    cycle = list(answers)
    random.Random(f"{SEED}-{index}").shuffle(cycle)
    if cycle[0] == last:  # never the same country two days in a row
        cycle[0], cycle[-1] = cycle[-1], cycle[0]
    return cycle


def extend(schedule, answers, min_days):
    days, cycles = schedule["days"], schedule["cycles"]
    while len(days) < min_days:
        days += new_cycle(answers, cycles, days[-1] if days else None)
        cycles += 1
    return {"cycles": cycles, "days": days}


def main():
    schedule = {"cycles": 0, "days": []}
    if SCHEDULE_FILE.exists():
        schedule = json.load(open(SCHEDULE_FILE, encoding="utf-8"))
    before = len(schedule["days"])
    schedule = extend(schedule, possible_answers(), MIN_DAYS)
    with open(SCHEDULE_FILE, "w", encoding="utf-8") as f:
        json.dump(schedule, f)
        f.write("\n")
    print(f"{before} -> {len(schedule['days'])} days ({schedule['cycles']} cycles)")


if __name__ == "__main__":
    main()
