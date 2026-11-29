from dataclasses import dataclass, fields

import flet as ft


@dataclass
class Palette:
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
    heart: str
    gold: str
    on_gold: str
    shadow: str
    faded: float


THEMES = {
    "classic": Palette(
        background="images/parchment.jpg", surface="#F5E6C8", elevated="#3B2412",
        primary="#6B4226", border="#3B2412", accent="#6B4226", text_primary="#3B2412",
        on_primary="#F5E6C8", text_muted="#6B4226", correct="#4F6B2E", wrong="#8B2E1F",
        heart="#D62828", gold="#C49A58", on_gold="#3B2412", shadow="#3B2412", faded=0.45,
    ),
    "dark": Palette(
        background="images/parchment_dark.jpg", surface="#34251B", elevated="#453020",
        primary="#6D472D", border="#58402C", accent="#C49A58", text_primary="#E8D5B3",
        on_primary="#E8D5B3", text_muted="#8E765D", correct="#55764C", wrong="#A64D40",
        heart="#D62828", gold="#C49A58", on_gold="#34251B", shadow="#1A110A", faded=0.6,
    ),
}
DEFAULT_THEME = "classic"

palette = Palette(**vars(THEMES[DEFAULT_THEME]))
theme_name = DEFAULT_THEME


def set_theme(name: str | None) -> None:
    """`palette` is changed in place, so every importer sees the new colors."""
    global theme_name
    theme_name = name if name in THEMES else DEFAULT_THEME
    for f in fields(Palette):
        setattr(palette, f.name, getattr(THEMES[theme_name], f.name))


def paper(name: str | None = None) -> ft.DecorationImage:
    src = THEMES[name].background if name else palette.background
    return ft.DecorationImage(src=src, fit=ft.BoxFit.COVER)

MAIN_FONT = "Fell"
MAIN_FONT_FILE = "fonts/IMFellEnglishSC-Regular.ttf"
NUMBER_FONT = "Roboto"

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
CHOICE_MAX_LINES = 2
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
PULSE_SCALE = 1.04
SHAKE_STEPS = [-0.05, 0.05, -0.04, 0.04, -0.02, 0]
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
        side=ft.BorderSide(2, palette.border),
        elevation=4,
    )


def choice_style(fill=None):
    style = button_style(fill)
    style.padding = ft.Padding.symmetric(horizontal=6, vertical=0)
    return style
