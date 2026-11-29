"""Render the SVG flags in flag_sources/ to PNGs in assets/flags/.

Why: the app's SVG reader (Flutter) skips CSS and parts of <use>, so some flags
drew black shields or lost symbols on phones. resvg is a full SVG renderer;
the app shows the PNGs it makes, which look the same on every device.

Run from the project folder after changing or adding SVGs:
    python tools/render_flags.py

Needs resvg-py, installed in .venv only (not in requirements.txt, so it
doesn't go into the APK).
"""

import json
from pathlib import Path

import resvg_py

ROOT = Path(__file__).resolve().parent.parent
SOURCES = ROOT / "flag_sources"
OUTPUT = ROOT / "assets" / "flags"
COUNTRIES_FILE = ROOT / "assets" / "countries.json"
WIDTH = 600  # twice the 300 px the flag is shown at, so it stays sharp

# Only the flags of countries the game knows. flag_sources/ also has a few
# the game never asks about (England, Scotland, Wales, Northern Ireland);
# rendering them would only make the APK bigger.
with open(COUNTRIES_FILE, encoding="utf-8") as f:
    codes = {item["code"].lower() for item in json.load(f)}

OUTPUT.mkdir(parents=True, exist_ok=True)
svgs = sorted(svg for svg in SOURCES.glob("*.svg") if svg.stem in codes)
for svg in svgs:
    png = resvg_py.svg_to_bytes(svg_path=str(svg), width=WIDTH)
    (OUTPUT / f"{svg.stem}.png").write_bytes(bytes(png))
print(f"rendered {len(svgs)} flags to {OUTPUT}")
