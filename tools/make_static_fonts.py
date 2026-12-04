"""Cut fixed weights out of Google's variable fonts (Flet loads one weight per file).

Run from the project folder: python tools/make_static_fonts.py <Fredoka-VF.ttf> <Nunito-VF.ttf>
Needs fontTools, installed in .venv only.
"""

import sys
from pathlib import Path

from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

FONTS = Path(__file__).parent.parent / "app" / "src" / "main" / "assets" / "fonts"
WEIGHTS = {
    "Fredoka": {"Medium": 500, "SemiBold": 600, "Bold": 700},
    "Nunito": {"SemiBold": 600, "Bold": 700, "ExtraBold": 800},
}


def cut(variable_file, family):
    out = FONTS / family
    out.mkdir(exist_ok=True)
    for style, weight in WEIGHTS[family].items():
        font = TTFont(variable_file)
        axes = {"wght": weight}
        if "wdth" in [a.axisTag for a in font["fvar"].axes]:
            axes["wdth"] = 100
        instantiateVariableFont(font, axes, inplace=True, updateFontNames=True)
        font.save(out / f"{family}-{style}.ttf")
        print("wrote", out / f"{family}-{style}.ttf")


if __name__ == "__main__":
    cut(sys.argv[1], "Fredoka")
    cut(sys.argv[2], "Nunito")
