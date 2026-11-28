import time

import flet as ft
from countries import load_countries
from game import (
    new_game, next_country, flags_shown, answer_right, answer_wrong, is_over, is_won,
)

# Treasure-map palette: dark ink on old paper, leather-like buttons.
INK = "#3B2412"
CREAM = "#F5E6C8"
LEATHER = "#6B4226"
MOSS = "#4F6B2E"
WAX_RED = "#8B2E1F"
HEART_RED = "#D62828"

# Fonts. MAIN_FONT is the app-wide theme font (file in assets/fonts/).
# NUMBER_FONT is only for the score: Fell draws digits at lowercase height
# ("old-style" numerals), so the score uses a font with full-height digits.
MAIN_FONT = "Fell"
MAIN_FONT_FILE = "fonts/IMFellEnglishSC-Regular.ttf"
NUMBER_FONT = "Roboto"

# Text and icon sizes.
TITLE_SIZE = 64
ANSWER_SIZE = 30
BUTTON_TEXT_SIZE = 24
SUBTITLE_SIZE = 32
LABEL_SIZE = 20
SCORE_SIZE = 36
PROGRESS_SIZE = 20
BUTTON_ICON_SIZE = 34
# Sized so 5 hearts and a 4-digit score (max is 2500) fit in one row.
HEART_SIZE = 24

# Layout. Sizes that depend on each other are computed, not typed twice:
# change FLAG_WIDTH and the frame, status bar, answer box and buttons follow.
FLAG_WIDTH = 300
FLAG_HEIGHT = 200
FRAME_PADDING = 12
FRAME_WIDTH = FLAG_WIDTH + 2 * FRAME_PADDING
FRAME_HEIGHT = FLAG_HEIGHT + 2 * FRAME_PADDING
CONTENT_WIDTH = FRAME_WIDTH  # everything on the game screen lines up with the frame
ANSWER_HEIGHT = 125  # fits a three-line country name at ANSWER_SIZE
GAP = 20  # space between elements on the game screen
HOME_GAP = 30  # space between title and buttons on the home screen
BUTTON_WIDTH = 240
BUTTON_HEIGHT = 56
HALF_BUTTON_WIDTH = (CONTENT_WIDTH - GAP) // 2  # check/X buttons share one row
CORNER_RADIUS = 12

# Opening fade-in. The wait is a guess at how long the font takes to load:
# raise it if the title still switches fonts on a slow phone.
FONT_LOAD_WAIT_S = 0.3
FADE_IN_MS = 400

# "No lives" mode: how many flags the player can choose (None = all countries).
FLAG_COUNT_OPTIONS = [10, 25, 50, 100, None]

# Every screen uses the same old-paper background (assets/images/parchment.jpg).
PARCHMENT = ft.BoxDecoration(
    image=ft.DecorationImage(src="images/parchment.jpg", fit=ft.BoxFit.COVER)
)


def styled_button(
    label, color, on_click=None, visible=True, disabled=False, width=BUTTON_WIDTH,
    icon=None, label_icon=None, label_icon_color=None,
):
    # One place defines how every button looks, so all screens stay consistent.
    # icon: the button shows only that icon (label is unused).
    # label_icon: the button shows the label followed by that icon ("Flags - ♥").
    if icon:
        content = ft.Icon(icon, size=BUTTON_ICON_SIZE)
    elif label_icon:
        content = ft.Row(
            alignment=ft.MainAxisAlignment.CENTER,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=8,
            controls=[
                ft.Text(label, size=BUTTON_TEXT_SIZE, weight=ft.FontWeight.BOLD),
                ft.Icon(label_icon, size=BUTTON_TEXT_SIZE, color=label_icon_color),
            ],
        )
    else:
        content = ft.Text(label, size=BUTTON_TEXT_SIZE, weight=ft.FontWeight.BOLD)
    return ft.Button(
        content=content,
        width=width,
        height=BUTTON_HEIGHT,
        on_click=on_click,
        visible=visible,
        disabled=disabled,
        style=ft.ButtonStyle(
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
        ),
    )


def main(page: ft.Page):
    page.fonts = {MAIN_FONT: MAIN_FONT_FILE}
    page.theme = ft.Theme(font_family=MAIN_FONT)
    countries = load_countries()

    # Settings of the current mode, used by every new game until the mode changes.
    # They live here, not in game.py: which mode is picked is an interface choice.
    unlimited_lives = False
    flag_count = None  # None = all countries

    game = new_game(countries)
    country = next_country(game)
    answer_text = ft.Text(
        "", size=ANSWER_SIZE, weight=ft.FontWeight.BOLD, color=INK, text_align=ft.TextAlign.CENTER
    )
    # Status bar: big score number on the left; on the right, one heart per remaining
    # life, or an infinity sign in "no lives" mode. The score sits in a leather "badge".
    score_number = ft.Text(
        "0", size=SCORE_SIZE, weight=ft.FontWeight.BOLD, color=CREAM, font_family=NUMBER_FONT
    )
    score_badge = ft.Container(
        content=score_number,
        bgcolor=LEATHER,
        border=ft.Border.all(2, INK),
        border_radius=CORNER_RADIUS,
        padding=ft.Padding.symmetric(horizontal=12, vertical=0),
    )
    hearts = ft.Row(spacing=2)
    status_bar = ft.Row(
        width=CONTENT_WIDTH,
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
        controls=[
            ft.Row(
                spacing=10,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Text("Score", size=LABEL_SIZE, weight=ft.FontWeight.BOLD, color=INK),
                    score_badge,
                ],
            ),
            hearts,
        ],
    )

    # Progress ("12/25"), right-aligned just above the flag. Shown in both modes.
    progress_text = ft.Text(
        "", size=PROGRESS_SIZE, weight=ft.FontWeight.BOLD, color=INK, font_family=NUMBER_FONT
    )
    progress_row = ft.Row(
        width=CONTENT_WIDTH, alignment=ft.MainAxisAlignment.END, controls=[progress_text]
    )

    def update_status():
        # The only place that turns score/lives/progress into what's on screen.
        score_number.value = str(game.score)
        if game.lives is None:
            hearts.controls = [ft.Icon(ft.Icons.ALL_INCLUSIVE, color=INK, size=HEART_SIZE + 8)]
        else:
            hearts.controls = [
                ft.Icon(ft.Icons.FAVORITE, color=HEART_RED, size=HEART_SIZE)
                for _ in range(game.lives)
            ]
        progress_text.value = f"{flags_shown(game)}/{game.total}"

    update_status()

    def flag_src(country):
        return f"flags/{country.code.lower()}.svg"

    # Flags have different proportions. A fixed box with fit=CONTAIN scales each
    # flag to fit inside it, so the flag's size never pushes the buttons around.
    flag_image = ft.Image(
        src=flag_src(country), width=FLAG_WIDTH, height=FLAG_HEIGHT, fit=ft.BoxFit.CONTAIN
    )
    # The flag sits in a cream "frame", like a picture pinned to the map.
    flag_box = ft.Container(
        content=flag_image,
        width=FRAME_WIDTH,
        height=FRAME_HEIGHT,
        padding=FRAME_PADDING,
        alignment=ft.Alignment.CENTER,
        bgcolor=CREAM,
        border=ft.Border.all(3, INK),
        border_radius=8,
    )

    # Fixed-height slot for the answer: empty or a long three-line name
    # takes the same space, so the buttons below stay in place.
    answer_box = ft.Container(
        content=answer_text, width=CONTENT_WIDTH, height=ANSWER_HEIGHT, alignment=ft.Alignment.CENTER
    )

    def show_answer(e):
        answer_text.value = game.current.name
        button_answer.visible = False
        button_right.visible = True
        button_wrong.visible = True

    def after_answer(output: bool):
        if output:
            answer_right(game)
        else:
            answer_wrong(game)
        if is_over(game):
            # End screen: win or loss (game.py decides which), plus the final score.
            button_answer.visible = False
            button_right.visible = False
            button_wrong.visible = False
            flag_box.visible = False  # hide the whole frame, not just the flag
            button_restart.visible = True

            result = "You've won!" if is_won(game) else "Game over"
            answer_text.value = f"{result}\nScore: {game.score}"
        else:
            country = next_country(game)
            flag_image.src = flag_src(country)
            answer_text.value = ""
            button_answer.visible = True
            button_right.visible = False
            button_wrong.visible = False

        update_status()

    def right_click(e):
        after_answer(True)

    def wrong_click(e):
        after_answer(False)

    def reset_game():
        # Starts a new game with the current mode settings ("Play again" keeps them).
        nonlocal game
        game = new_game(countries, unlimited_lives=unlimited_lives, flag_count=flag_count)
        country = next_country(game)
        answer_text.value = ""
        update_status()
        flag_image.src = flag_src(country)
        flag_box.visible = True
        # Back to the "question" phase. The check/X buttons must be hidden too: the
        # player may have left the last game (🏠 or back) with the answer revealed.
        button_answer.visible = True
        button_right.visible = False
        button_wrong.visible = False
        button_restart.visible = False

    # Each mode has a route prefix: "/flags" (with lives) and "/nolives".
    # "<prefix>" is its "how many flags?" screen, "<prefix>/game" its game screen.
    def start_game(unlimited, count):
        nonlocal unlimited_lives, flag_count
        unlimited_lives = unlimited
        flag_count = count
        reset_game()
        prefix = "/nolives" if unlimited else "/flags"
        page.navigate(f"{prefix}/game")

    def count_button(count, unlimited):
        # One button per option on a "how many flags?" screen.
        label = "All" if count is None else str(count)
        return styled_button(label, LEATHER, on_click=lambda: start_game(unlimited, count))

    def count_view(prefix, title, unlimited):
        # The "how many flags?" screen of one mode.
        return ft.View(
            route=prefix,
            decoration=PARCHMENT,
            bgcolor=ft.Colors.TRANSPARENT,
            appbar=app_bar(title),
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            vertical_alignment=ft.MainAxisAlignment.CENTER,
            spacing=GAP,
            controls=[
                ft.Text("How many flags?", size=SUBTITLE_SIZE, weight=ft.FontWeight.BOLD, color=INK),
                *[count_button(count, unlimited) for count in FLAG_COUNT_OPTIONS],
            ],
        )

    def app_bar(title):
        return ft.AppBar(
            title=ft.Text(title, weight=ft.FontWeight.BOLD),
            center_title=True,
            bgcolor=LEATHER,
            color=CREAM,
            actions=[
                ft.IconButton(ft.Icons.HOME, on_click=lambda: page.navigate("/")),
            ],
        )

    # Home content, created once (not inside route_change) so the fade-in below
    # only happens when the app opens, not every time the player returns home.
    # It starts invisible: the custom font loads after the first frame, so this
    # hides the moment the title switches from the default font to Fell.
    home_content = ft.Container(
        opacity=0,
        animate_opacity=ft.Animation(FADE_IN_MS, ft.AnimationCurve.EASE_IN),
        content=ft.Column(
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=HOME_GAP,
            controls=[
                ft.Text("Flaguessr", size=TITLE_SIZE, weight=ft.FontWeight.BOLD, color=INK),
                styled_button(
                    "Flags -", LEATHER, on_click=lambda: page.navigate("/flags"),
                    label_icon=ft.Icons.FAVORITE, label_icon_color=HEART_RED,
                ),
                styled_button(
                    "Flags -", LEATHER, on_click=lambda: page.navigate("/nolives"),
                    label_icon=ft.Icons.ALL_INCLUSIVE,
                ),
                # Visible but disabled until the capitals mode exists.
                styled_button("Capitals", LEATHER, disabled=True),
            ],
        ),
    )

    def route_change():
        # Rebuild the stack of screens from scratch to match page.route.
        page.views.clear()

        # Home is always at the bottom of the stack.
        page.views.append(
            ft.View(
                route="/",
                decoration=PARCHMENT,
                bgcolor=ft.Colors.TRANSPARENT,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                vertical_alignment=ft.MainAxisAlignment.CENTER,
                controls=[home_content],
            )
        )

        # Each mode's "how many flags?" screen sits on top of home, so the back
        # gesture from its game returns there, and from there returns home.
        if page.route.startswith("/flags"):
            page.views.append(count_view("/flags", "Flags", unlimited=False))
        if page.route.startswith("/nolives"):
            page.views.append(count_view("/nolives", "No lives", unlimited=True))

        # The game screen goes on top, for either mode. Both use the same controls.
        if page.route in ("/flags/game", "/nolives/game"):
            page.views.append(
                ft.View(
                    route=page.route,
                    decoration=PARCHMENT,
                    bgcolor=ft.Colors.TRANSPARENT,
                    appbar=app_bar("No lives" if unlimited_lives else "Flags"),
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.SafeArea(
                            content=ft.Column(
                                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                                spacing=GAP,
                                controls=[
                                    status_bar,
                                    progress_row,
                                    flag_box,
                                    answer_box,
                                    # Only one of these is visible at a time, and they
                                    # all sit in the same spot under the answer.
                                    button_answer,
                                    ft.Row(
                                        controls=[button_right, button_wrong],
                                        alignment=ft.MainAxisAlignment.CENTER,
                                        spacing=GAP,
                                    ),
                                    button_restart,
                                ],
                            )
                        )
                    ],
                )
            )

        page.update()

    def view_pop(e):
        # Runs on the back arrow / Android back gesture.
        page.views.remove(e.view)
        page.navigate(page.views[-1].route)

    button_answer = styled_button("Show answer", LEATHER, on_click=show_answer)
    button_right = styled_button(
        "got it", MOSS, on_click=right_click, visible=False, width=HALF_BUTTON_WIDTH,
        icon=ft.Icons.CHECK,
    )
    button_wrong = styled_button(
        "missed", WAX_RED, on_click=wrong_click, visible=False, width=HALF_BUTTON_WIDTH,
        icon=ft.Icons.CLOSE,
    )
    button_restart = styled_button("Play again", LEATHER, on_click=reset_game, visible=False)

    page.on_route_change = route_change
    page.on_view_pop = view_pop
    route_change()

    # Give the font time to load while the home is invisible, then fade it in.
    time.sleep(FONT_LOAD_WAIT_S)
    home_content.opacity = 1
    page.update()


ft.run(main, assets_dir="assets")
