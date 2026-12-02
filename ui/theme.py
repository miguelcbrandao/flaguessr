from dataclasses import dataclass, fields

import flet as ft


@dataclass
class Palette:
    """Colors are "#RRGGBB", or "#RRGGBB,0.12" for a color at 12% opacity."""
    background: str
    surface: str
    elevated: str
    primary: str
    border: str
    accent: str
    text_primary: str
    on_primary: str
    text_muted: str
    correct: str
    wrong: str
    correct_light: str  # ✓ and ✕ on the dark daily card
    wrong_light: str
    heart: str
    gold: str
    on_gold: str
    shadow: str
    primary_shadow: str
    highlight_start: str
    highlight_end: str
    icon: str
    track: str
    gold_shadow: str
    gold_soft: str
    record: str
    record_soft: str
    badge: str
    on_badge: str
    card_border: str | None  # None: borderless cards
    selection_soft: str
    trophy: str
    cta: str  # the main button
    on_cta: str
    cta_shadow: str
    fade: str  # solid color behind a fixed footer's fade
    difficulty: tuple  # the Easy / Medium / Hard dots
    mode_colors: dict  # mode -> (color, soft color)
    region_colors: dict  # continent -> its Progress bar color
    faded: float


def same_for_all(keys, value):
    return {key: value for key in keys}


GAME_MODES = ("flags", "capitals", "match")
CONTINENTS = ("Africa", "Americas", "Asia", "Europe", "Oceania")

THEMES = {
    "classic_light": Palette(
        background="images/parchment.jpg", surface="#F5E6C8", elevated="#3B2412",
        primary="#6B4226", border="#3B2412", accent="#6B4226", text_primary="#3B2412",
        on_primary="#F5E6C8", text_muted="#6B4E33", correct="#4F6B2E", wrong="#8B2E1F",
        correct_light="#9CC27A", wrong_light="#E39A8A",
        heart="#D62828", gold="#C49A58", on_gold="#3B2412", shadow="#3B2412",
        primary_shadow="#3B2412", highlight_start="#3B2412", highlight_end="#3B2412",
        icon="#3B2412", track="#3B2412,0.14", gold_shadow="#3B2412", gold_soft="#C49A58,0.12",
        record="#4F6B2E", record_soft="#4F6B2E,0.14", badge="#6B4226", on_badge="#F5E6C8",
        mode_colors=same_for_all(GAME_MODES, ("#3B2412", "#F5E6C8")),
        region_colors=same_for_all(CONTINENTS, "#6B4226"),
        card_border="#3B2412", selection_soft="#6B4226,0.16", trophy="#8A5A1E",
        cta="#6B4226", on_cta="#F5E6C8", cta_shadow="#3B2412",
        fade="#B39468", difficulty=("#3DBE77", "#FFC531", "#FF6B81"),
        faded=0.45,
    ),
    "classic_dark": Palette(
        background="images/parchment_dark.jpg", surface="#34251B", elevated="#453020",
        primary="#6D472D", border="#58402C", accent="#C49A58", text_primary="#E8D5B3",
        on_primary="#E8D5B3", text_muted="#B39A7C", correct="#55764C", wrong="#A64D40",
        correct_light="#9CC27A", wrong_light="#E39A8A",
        heart="#E05A4A", gold="#C49A58", on_gold="#34251B", shadow="#1A110A",
        primary_shadow="#1A110A", highlight_start="#453020", highlight_end="#453020",
        icon="#E8D5B3", track="#E8D5B3,0.12", gold_shadow="#1A110A", gold_soft="#C49A58,0.12",
        record="#55764C", record_soft="#55764C,0.14", badge="#6D472D", on_badge="#E8D5B3",
        mode_colors=same_for_all(GAME_MODES, ("#E8D5B3", "#34251B")),
        region_colors=same_for_all(CONTINENTS, "#C49A58"),
        card_border="#58402C", selection_soft="#C49A58,0.18", trophy="#C49A58",
        cta="#C49A58", on_cta="#34251B", cta_shadow="#1A110A",
        fade="#30271C", difficulty=("#5BD08D", "#FFC531", "#FF5C74"),
        faded=0.6,
    ),
    "modern_light": Palette(
        background="images/modern_bg.png", surface="#FFFFFF", elevated="#2459E8",
        primary="#2459E8", border="#D5DCF2", accent="#2459E8", text_primary="#1B1F3B",
        on_primary="#FFFFFF", text_muted="#5A6080", correct="#12804A", wrong="#D92D4A",
        correct_light="#A7F3C4", wrong_light="#FFB3BF",
        heart="#E8344E", gold="#FFC531", on_gold="#1B1F3B", shadow="#D5DCF2",
        primary_shadow="#1A3FB0", highlight_start="#2459E8", highlight_end="#5B3FE0",
        icon="#2459E8", track="#DDE3FA", gold_shadow="#C98F00", gold_soft="#FFF4D1",
        record="#12804A", record_soft="#DDF3E6", badge="#E3EAFF", on_badge="#2459E8",
        mode_colors={
            "flags": ("#2459E8", "#2459E8,0.14"),
            "capitals": ("#E8590C", "#E8590C,0.14"),
            "match": ("#C2255C", "#C2255C,0.14"),
        },
        region_colors={
            "Africa": "#E8590C", "Americas": "#12804A", "Asia": "#C2255C",
            "Europe": "#2459E8", "Oceania": "#0E8FA8",
        },
        card_border=None, selection_soft="#E3EAFF", trophy="#B87F00",
        cta="#FFC531", on_cta="#1B1F3B", cta_shadow="#C98F00",
        fade="#F5F7FF", difficulty=("#3DBE77", "#FFC531", "#FF6B81"),
        faded=0.45,
    ),
    "modern_dark": Palette(
        background="images/modern_bg_dark.png", surface="#1A1F3D", elevated="#2B4FD6",
        primary="#3A66F0", border="#070914", accent="#3A66F0", text_primary="#EEF1FF",
        on_primary="#FFFFFF", text_muted="#A3AACB", correct="#12804A", wrong="#D92D4A",
        correct_light="#A7F3C4", wrong_light="#FFB3BF",
        heart="#FF5C74", gold="#FFC531", on_gold="#1B1F3B", shadow="#070914",
        primary_shadow="#1A2E80", highlight_start="#2B4FD6", highlight_end="#5A36D6",
        icon="#9DB5FF", track="#262C4D", gold_shadow="#8F6500", gold_soft="#FFC531,0.12",
        record="#5BD08D", record_soft="#5BD08D,0.14", badge="#26305E", on_badge="#9DB5FF",
        mode_colors={
            "flags": ("#3A66F0", "#3A66F0,0.24"),
            "capitals": ("#E8590C", "#E8590C,0.24"),
            "match": ("#C2255C", "#C2255C,0.24"),
        },
        region_colors={
            "Africa": "#E8590C", "Americas": "#12804A", "Asia": "#C2255C",
            "Europe": "#3A66F0", "Oceania": "#0E8FA8",
        },
        card_border=None, selection_soft="#3A66F0,0.22", trophy="#FFC531",
        cta="#FFC531", on_cta="#1B1F3B", cta_shadow="#8F6500",
        fade="#0F1226", difficulty=("#5BD08D", "#FFC531", "#FF5C74"),
        faded=0.45,
    ),
}
STYLES = ("classic", "modern")
BRIGHTNESSES = ("light", "dark")
DEFAULT_THEME = "classic_light"
OLD_THEME_NAMES = {"classic": "classic_light", "dark": "classic_dark"}

FONT_FILES = {
    "Fell": "fonts/IMFellEnglishSC-Regular.ttf",
    "Fredoka": "fonts/Fredoka/Fredoka-SemiBold.ttf",
    "FredokaBold": "fonts/Fredoka/Fredoka-Bold.ttf",
    "Nunito": "fonts/Nunito/Nunito-SemiBold.ttf",
    "NunitoBold": "fonts/Nunito/Nunito-ExtraBold.ttf",
}


@dataclass
class Fonts:
    """Font families by role. A bold family equal to the regular one means fake bold."""
    title: str
    title_bold: str
    small: str  # texts up to SMALL_TEXT_SIZE
    small_bold: str
    number: str
    number_bold: str


THEME_FONTS = {
    "classic": Fonts("Fell", "Fell", "Fell", "Fell", "Roboto", "Roboto"),
    "modern": Fonts("Fredoka", "FredokaBold", "Nunito", "NunitoBold", "Nunito", "NunitoBold"),
}
SMALL_TEXT_SIZE = 16

palette = Palette(**vars(THEMES[DEFAULT_THEME]))
fonts = Fonts(**vars(THEME_FONTS["classic"]))
theme_name = DEFAULT_THEME


def style_of(name: str) -> str:
    """"modern_dark" -> "modern"."""
    return name.split("_")[0]


def brightness_of(name: str) -> str:
    """"modern_dark" -> "dark"."""
    return name.split("_")[1]


def theme_for(style: str, brightness: str) -> str:
    return f"{style}_{brightness}"


def is_modern() -> bool:
    return style_of(theme_name) == "modern"


def font(role: str, bold: bool = False) -> tuple[str, ft.FontWeight]:
    """(family, weight) for a role: "title", "small" or "number"."""
    regular = getattr(fonts, role)
    family = getattr(fonts, f"{role}_bold") if bold else regular
    fake_bold = bold and family == regular
    return family, ft.FontWeight.BOLD if fake_bold else ft.FontWeight.NORMAL


def set_theme(name: str | None) -> None:
    """`palette` is changed in place, so every importer sees the new colors."""
    global theme_name
    name = OLD_THEME_NAMES.get(name, name)
    theme_name = name if name in THEMES else DEFAULT_THEME
    for f in fields(Palette):
        setattr(palette, f.name, getattr(THEMES[theme_name], f.name))
    for f in fields(Fonts):
        setattr(fonts, f.name, getattr(THEME_FONTS[style_of(theme_name)], f.name))


def paper(name: str | None = None) -> ft.DecorationImage:
    src = THEMES[name].background if name else palette.background
    return ft.DecorationImage(src=src, fit=ft.BoxFit.COVER)


TITLE_SIZE = 64
ANSWER_SIZE = 30
RESULT_SIZE = 48
CONGRATS_SIZE = 30
FACE_SIZE = 110
BEST_SIZE = 20
TROPHY_SIZE = 18
BUTTON_TEXT_SIZE = 24
SUBTITLE_SIZE = 32
LABEL_SIZE = 20
SCORE_SIZE = 36
PROGRESS_SIZE = 20
BUTTON_ICON_SIZE = 34
CHOICE_TEXT_SIZE = 22
CHOICE_MIN_SIZE = 18
GRID_CHOICE_SIZE = 18
GRID_CHOICE_MIN_SIZE = 14
CHOICE_MAX_LINES = 2
LIST_CHOICE_LINES = 1
FRAME_NAME_LINES = 3
CHAR_WIDTH = 0.52
QUESTION_SIZE = 26
FRAME_NAME_SIZE = 36
HINT_SIZE = 16
HEADER_SIZE = 30
SECTION_SIZE = 20

HEART_SIZE = 22
HEART_SPACING = 1
HEARTS_WIDTH = 7 * HEART_SIZE + 6 * HEART_SPACING


def heart_size(lives):
    """Largest heart size (at most HEART_SIZE) that fits `lives` hearts in HEARTS_WIDTH."""
    if lives <= 0:
        return HEART_SIZE
    fitting = (HEARTS_WIDTH - (lives - 1) * HEART_SPACING) // lives
    return min(HEART_SIZE, fitting)


def wrapped_lines(text, line_chars):
    """How many lines `text` takes, wrapped at spaces, `line_chars` letters per line."""
    lines, used = 0, 0
    for word in text.split():
        if lines and used + 1 + len(word) <= line_chars:
            used += 1 + len(word)
            continue
        pieces = -(-len(word) // line_chars)  # a word longer than a line breaks inside
        lines += pieces
        used = len(word) - (pieces - 1) * line_chars
    return lines


def fit_size(text, width, lines, size, minimum):
    """The largest font size, `size` down to `minimum`, that fits `text` in `lines` lines."""
    for candidate in range(size, minimum, -1):
        line_chars = max(1, int(width / (CHAR_WIDTH * candidate)))
        if wrapped_lines(text, line_chars) <= lines:
            return candidate
    return minimum


CONTENT_WIDTH = 332
FRAME_PADDING = 14
FRAME_HEIGHT = 232
FLAG_WIDTH = CONTENT_WIDTH - 2 * FRAME_PADDING
FLAG_HEIGHT = FRAME_HEIGHT - 2 * FRAME_PADDING
GAP = 12
SETUP_GAP = 14
BUTTON_WIDTH = 240
BUTTON_HEIGHT = 56
HALF_BUTTON_WIDTH = (CONTENT_WIDTH - GAP) // 2
THIRD_BUTTON_WIDTH = (CONTENT_WIDTH - 2 * GAP) // 3
LIST_CHOICE_HEIGHT = 60
LIST_FLAG_CHOICE_HEIGHT = 76
GRID_CHOICE_HEIGHT = 92
QUESTION_HEIGHT = 70
CHOICE_MARK_SIZE = 16
CORNER_RADIUS = 14
CHIP_OPACITY = 0.6

FONT_LOAD_WAIT_S = 0.3
FADE_IN_MS = 400

FLAG_SLIDE_MS = 300
FLAG_OUT_MS = 150
FLAG_PARK_MS = 1
CHOICES_FADE_MS = 250
PULSE_MS = 160
SHAKE_MS = 60
FLAG_START_OFFSET = 0.4

def button_style(fill=None):
    """fill=None, not palette.primary: a default value would freeze the color at import."""
    fill = fill or palette.primary
    return ft.ButtonStyle(
        bgcolor={
            ft.ControlState.DEFAULT: fill,
            ft.ControlState.DISABLED: ft.Colors.with_opacity(0.35, fill),
        },
        color={
            ft.ControlState.DEFAULT: palette.on_primary,
            ft.ControlState.DISABLED: ft.Colors.with_opacity(0.7, palette.on_primary),
        },
        shape=ft.RoundedRectangleBorder(radius=CORNER_RADIUS),
        side=None if is_modern() else ft.BorderSide(2, palette.border),
        elevation=0 if is_modern() else 4,
    )


def choice_style(fill=None):
    style = button_style(fill)
    style.padding = ft.Padding.symmetric(horizontal=6, vertical=0)
    return style
