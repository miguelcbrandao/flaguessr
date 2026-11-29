"""Everything about how the app looks: colors (themes), fonts, sizes, layout and
button styles."""

from dataclasses import dataclass, fields

import flet as ft


# --- themes ------------------------------------------------------------------------
# Colors are named by what they do (tokens), not by what they look like, so a
# theme is just another set of values. Screens read `palette.<token>` while they
# are built; changing theme rebuilds them (main.py), like changing language.

@dataclass
class Palette:
    background: str  # the paper image behind every screen (under assets/)
    surface: str  # the flag's frame, cards
    elevated: str  # what stands out from the rest (the World card)
    primary: str  # buttons and the top bar
    border: str  # outlines
    accent: str  # highlights: the Progress bars, the chosen theme
    text_primary: str  # text on the background and on surfaces
    on_primary: str  # text and icons on buttons
    text_muted: str  # quiet text ("No mistakes to practice")
    correct: str  # the right answer
    wrong: str  # a wrong pick
    heart: str  # lives
    faded: float  # opacity of the options not chosen (dark paper needs more)


THEMES = {
    # Treasure map: dark ink on old paper, leather-like buttons.
    "classic": Palette(
        background="images/parchment.jpg", surface="#F5E6C8", elevated="#3B2412",
        primary="#6B4226", border="#3B2412", accent="#6B4226", text_primary="#3B2412",
        on_primary="#F5E6C8", text_muted="#3B2412", correct="#4F6B2E", wrong="#8B2E1F",
        heart="#D62828", faded=0.45,
    ),
    # The same map at night.
    "dark": Palette(
        background="images/parchment_dark.jpg", surface="#34251B", elevated="#453020",
        primary="#6D472D", border="#58402C", accent="#C49A58", text_primary="#E8D5B3",
        on_primary="#E8D5B3", text_muted="#8E765D", correct="#55764C", wrong="#A64D40",
        heart="#D62828", faded=0.6,
    ),
}
DEFAULT_THEME = "classic"

palette = Palette(**vars(THEMES[DEFAULT_THEME]))  # the colors in use
theme_name = DEFAULT_THEME


def set_theme(name: str | None) -> None:
    """Use theme `name` from now on (unknown or None: the default). `palette` is
    changed in place, so every module that imported it sees the new colors."""
    global theme_name
    theme_name = name if name in THEMES else DEFAULT_THEME
    for f in fields(Palette):
        setattr(palette, f.name, getattr(THEMES[theme_name], f.name))


def paper(name: str | None = None) -> ft.DecorationImage:
    """The theme's background image (the current theme, or theme `name`), for a
    Container's `image`. A View needs it wrapped: ft.BoxDecoration(image=paper())."""
    src = THEMES[name].background if name else palette.background
    return ft.DecorationImage(src=src, fit=ft.BoxFit.COVER)

# Fonts. MAIN_FONT is the app-wide theme font (file in assets/fonts/).
# NUMBER_FONT is only for numbers: Fell draws digits at lowercase height
# ("old-style" numerals), so numbers use a font with full-height digits.
MAIN_FONT = "Fell"
MAIN_FONT_FILE = "fonts/IMFellEnglishSC-Regular.ttf"
NUMBER_FONT = "Roboto"

# Text and icon sizes.
TITLE_SIZE = 64
ANSWER_SIZE = 30  # "Score: 120" on the end screen
RESULT_SIZE = 48  # "Game over" / "You've won!" on the end screen
CONGRATS_SIZE = 30  # "Congratulations!" above "You've won!"
FACE_SIZE = 110  # the happy / sad face on the end screen
BEST_SIZE = 20  # "Best: 340" during the game and under the score at the end
TROPHY_SIZE = 18  # the small trophy next to a record on the setup screens
BUTTON_TEXT_SIZE = 24
SUBTITLE_SIZE = 32
LABEL_SIZE = 20
SCORE_SIZE = 36
PROGRESS_SIZE = 20
BUTTON_ICON_SIZE = 34
CHOICE_TEXT_SIZE = 18  # country names on the answer buttons
CHOICE_MAX_LINES = 2  # longer names are cut with "…" so every button keeps its size
QUESTION_SIZE = 26  # the country name asked about in Capitals mode
FRAME_NAME_SIZE = 36  # Flag Match: the country name, inside the flag's frame
HINT_SIZE = 16  # small explanations: under a setting, under a way to play, on a card

# Hearts get a fixed width next to the score: up to 5 at full size, and with more
# lives (up to 7) each heart shrinks so they all still fit in that width.
HEART_SIZE = 24
HEART_SPACING = 2
HEARTS_WIDTH = 5 * HEART_SIZE + 4 * HEART_SPACING


def heart_size(lives):
    """Largest heart size (at most HEART_SIZE) that fits `lives` hearts in HEARTS_WIDTH."""
    if lives <= 0:
        return HEART_SIZE
    fitting = (HEARTS_WIDTH - (lives - 1) * HEART_SPACING) // lives
    return min(HEART_SIZE, fitting)


# Layout. Sizes that depend on each other are computed, not typed twice:
# change FLAG_WIDTH and the frame, status bar, answer box and buttons follow.
FLAG_WIDTH = 300
FLAG_HEIGHT = 200
FRAME_PADDING = 12
FRAME_WIDTH = FLAG_WIDTH + 2 * FRAME_PADDING
FRAME_HEIGHT = FLAG_HEIGHT + 2 * FRAME_PADDING
CONTENT_WIDTH = FRAME_WIDTH  # everything on the game screen lines up with the frame
GAP = 20  # space between elements on the game screen
HOME_GAP = 30  # space between title and buttons on the home screen
SETUP_GAP = 14  # tighter than GAP so the setup screens fit a phone
BUTTON_WIDTH = 240
BUTTON_HEIGHT = 56
HALF_BUTTON_WIDTH = (CONTENT_WIDTH - GAP) // 2  # two buttons share one row
THIRD_BUTTON_WIDTH = (CONTENT_WIDTH - 2 * GAP) // 3  # three level buttons share one row
COUNT_BUTTON_WIDTH = 200  # narrower than BUTTON_WIDTH so button + record labels fit a phone
RECORD_LABEL_WIDTH = 64  # the record label beside each count button
RECORD_LABEL_SPACING = 8
CARD_HEIGHT = 76  # a continent card: its name and how many countries
CHOICE_HEIGHT = 72  # fits CHOICE_MAX_LINES lines at CHOICE_TEXT_SIZE
FLAG_CHOICE_HEIGHT = 96  # Flag Match: taller options, so the flags aren't tiny
FLAG_CHOICE_MARGIN = 8  # the button's color shows around a flag (green / red)
QUESTION_HEIGHT = 70  # fits a two-line country name at QUESTION_SIZE
CHOICE_PADDING = 6  # side padding inside answer buttons
CHOICE_MARK_SIZE = 18  # the ✓ / ✗ in an answer button's corner (colorblind mode)
CORNER_RADIUS = 12

# Opening fade-in. The wait is a guess at how long the font takes to load:
# raise it if the title still switches fonts on a slow phone.
FONT_LOAD_WAIT_S = 0.3
FADE_IN_MS = 400

# Animations on the game screen (milliseconds).
FLAG_SLIDE_MS = 300  # a new flag slides in from the right and fades in
FLAG_OUT_MS = 150  # the old flag slides out to the left and fades out
FLAG_PARK_MS = 1  # an invisible flag moving back to the right edge: instantly
CHOICES_FADE_MS = 250  # the four options fade in with each question
PULSE_MS = 160  # the correct answer grows a little and back
SHAKE_MS = 60  # each step of a wrong pick's side-to-side shake
PULSE_SCALE = 1.1
SHAKE_STEPS = [-0.05, 0.05, -0.04, 0.04, -0.02, 0]  # offsets, as fractions of the width
FLAG_START_OFFSET = 0.4  # how far a flag slides in/out, as a fraction of its width

def button_style(fill=None):
    """Leather-like look shared by every button; `fill` is its color (default:
    the theme's primary). A default of None, not palette.primary: a default value
    is computed once, when Python reads the function, and would miss theme changes."""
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
    """Like button_style, with less side padding, so long single words
    ("Antananarivo", "Ouagadougou") fit on one line instead of breaking mid-word."""
    style = button_style(fill)
    style.padding = ft.Padding.symmetric(horizontal=CHOICE_PADDING, vertical=0)
    return style
