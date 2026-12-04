"""Render flag_sources/*.svg to assets/flags/*.png (Flutter's SVG reader drew some wrong)."""

import json
from pathlib import Path

import resvg_py

ROOT = Path(__file__).resolve().parent.parent
SOURCES = ROOT / "flag_sources"
OUTPUT = ROOT / "app" / "src" / "main" / "assets" / "flags"
COUNTRIES_FILE = ROOT / "app" / "src" / "main" / "assets" / "countries.json"
WIDTH = 600

with open(COUNTRIES_FILE, encoding="utf-8") as f:
    codes = {item["code"].lower() for item in json.load(f)}

OUTPUT.mkdir(parents=True, exist_ok=True)
svgs = sorted(svg for svg in SOURCES.glob("*.svg") if svg.stem in codes)
for svg in svgs:
    png = resvg_py.svg_to_bytes(svg_path=str(svg), width=WIDTH)
    (OUTPUT / f"{svg.stem}.png").write_bytes(bytes(png))
print(f"rendered {len(svgs)} flags to {OUTPUT}")
