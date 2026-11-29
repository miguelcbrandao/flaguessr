"""Everything about how the app looks: colors, fonts, sizes, layout and button styles."""

import flet as ft

# Treasure-map palette: dark ink on old paper, leather-like buttons.
INK = "#3B2412"
CREAM = "#F5E6C8"
LEATHER = "#6B4226"
MOSS = "#4F6B2E"
WAX_RED = "#8B2E1F"
HEART_RED = "#D62828"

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
FADED = 0.45  # opacity of the not-selected options on the setup screens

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

# Every screen uses the same old-paper background (assets/images/parchment.jpg).
PARCHMENT = ft.BoxDecoration(
    image=ft.DecorationImage(src="images/parchment.jpg", fit=ft.BoxFit.COVER)
)


def button_style(color):
    """Leather-like look shared by every button; `color` is its fill."""
    return ft.ButtonStyle(
        bgcolor={
            ft.ControlState.DEFAULT: color,
            ft.ControlState.DISABLED: ft.Colors.with_opacity(0.35, color),
        },
        color={
            ft.ControlState.DEFAULT: CREAM,
            ft.ControlState.DISABLED: ft.Colors.with_opacity(0.7, CREAM),
        },
        shape=ft.RoundedRectangleBorder(radius=CORNER_RADIUS),
        side=ft.BorderSide(2, INK),
        elevation=4,
    )


def choice_style(color):
    """Like button_style, with less side padding, so long single words
    ("Antananarivo", "Ouagadougou") fit on one line instead of breaking mid-word."""
    style = button_style(color)
    style.padding = ft.Padding.symmetric(horizontal=CHOICE_PADDING, vertical=0)
    return style
