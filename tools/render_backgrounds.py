"""Draw the Modern theme's backgrounds: base color, a dot grid, two soft color blobs.

Run from the project folder: python tools/render_backgrounds.py (needs Pillow, .venv only).
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

OUT = Path(__file__).parent.parent / "app" / "src" / "main" / "assets" / "images"
WIDTH, HEIGHT = 1080, 2340  # a phone at 3x
SCALE = 3  # design pixels -> image pixels
GRID = 18 * SCALE
DOT_RADIUS = 0.6 * SCALE  # 1.2 px dots
BLUR = 140 * SCALE // 3

BACKGROUNDS = {
    "modern_bg.png": {
        "base": "#F5F7FF", "dots": "#DCE2F7",
        "top_left": ("#2459E8", 0.18), "bottom_right": ("#C2255C", 0.16),
    },
    "modern_bg_dark.png": {
        "base": "#0F1226", "dots": "#232A4A",
        "top_left": ("#4D7CFF", 0.22), "bottom_right": ("#FF5C96", 0.14),
    },
}


def rgb(hex_color):
    return tuple(int(hex_color[i:i + 2], 16) for i in (1, 3, 5))


def blob(center, radius, color, opacity):
    layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    x, y = center
    ImageDraw.Draw(layer).ellipse(
        (x - radius, y - radius, x + radius, y + radius), fill=(*rgb(color), round(255 * opacity))
    )
    return layer.filter(ImageFilter.GaussianBlur(BLUR))


def render(name, colors):
    image = Image.new("RGBA", (WIDTH, HEIGHT), (*rgb(colors["base"]), 255))
    draw = ImageDraw.Draw(image)
    for x in range(GRID // 2, WIDTH, GRID):
        for y in range(GRID // 2, HEIGHT, GRID):
            draw.ellipse((x - DOT_RADIUS, y - DOT_RADIUS, x + DOT_RADIUS, y + DOT_RADIUS),
                         fill=rgb(colors["dots"]))
    radius = WIDTH * 0.55
    image = Image.alpha_composite(image, blob((0, 0), radius, *colors["top_left"]))
    image = Image.alpha_composite(image, blob((WIDTH, HEIGHT), radius, *colors["bottom_right"]))
    image.convert("RGB").save(OUT / name, optimize=True)
    print("wrote", OUT / name)


if __name__ == "__main__":
    for name, colors in BACKGROUNDS.items():
        render(name, colors)
