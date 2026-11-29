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
    faded: float


THEMES = {
    "classic": Palette(
        background="images/parchment.jpg", surface="#F5E6C8", elevated="#3B2412",
        primary="#6B4226", border="#3B2412", accent="#6B4226", text_primary="#3B2412",
        on_primary="#F5E6C8", text_muted="#3B2412", correct="#4F6B2E", wrong="#8B2E1F",
        heart="#D62828", faded=0.45,
    ),
    "dark": Palette(
        background="images/parchment_dark.jpg", surface="#34251B", elevated="#453020",
        primary="#6D472D", border="#58402C", accent="#C49A58", text_primary="#E8D5B3",
        on_primary="#E8D5B3", text_muted="#8E765D", correct="#55764C", wrong="#A64D40",
        heart="#D62828", faded=0.6,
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
CHOICE_TEXT_SIZE = 18
CHOICE_MAX_LINES = 2
QUESTION_SIZE = 26
FRAME_NAME_SIZE = 36
HINT_SIZE = 16

HEART_SIZE = 24
HEART_SPACING = 2
HEARTS_WIDTH = 5 * HEART_SIZE + 4 * HEART_SPACING


def heart_size(lives):
    """Largest heart size (at most HEART_SIZE) that fits `lives` hearts in HEARTS_WIDTH."""
    if lives <= 0:
        return HEART_SIZE
    fitting = (HEARTS_WIDTH - (lives - 1) * HEART_SPACING) // lives
    return min(HEART_SIZE, fitting)


FLAG_WIDTH = 300
FLAG_HEIGHT = 200
FRAME_PADDING = 12
FRAME_WIDTH = FLAG_WIDTH + 2 * FRAME_PADDING
FRAME_HEIGHT = FLAG_HEIGHT + 2 * FRAME_PADDING
CONTENT_WIDTH = FRAME_WIDTH
GAP = 20
HOME_GAP = 30
SETUP_GAP = 14
BUTTON_WIDTH = 240
BUTTON_HEIGHT = 56
HALF_BUTTON_WIDTH = (CONTENT_WIDTH - GAP) // 2
THIRD_BUTTON_WIDTH = (CONTENT_WIDTH - 2 * GAP) // 3
COUNT_BUTTON_WIDTH = 200
RECORD_LABEL_WIDTH = 64
RECORD_LABEL_SPACING = 8
CARD_HEIGHT = 76
CHOICE_HEIGHT = 72
FLAG_CHOICE_HEIGHT = 96
FLAG_CHOICE_MARGIN = 8
QUESTION_HEIGHT = 70
CHOICE_PADDING = 6
CHOICE_MARK_SIZE = 18
CORNER_RADIUS = 12

FONT_LOAD_WAIT_S = 0.3
FADE_IN_MS = 400

FLAG_SLIDE_MS = 300
FLAG_OUT_MS = 150
FLAG_PARK_MS = 1
CHOICES_FADE_MS = 250
PULSE_MS = 160
SHAKE_MS = 60
PULSE_SCALE = 1.1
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
    style.padding = ft.Padding.symmetric(horizontal=CHOICE_PADDING, vertical=0)
    return style
