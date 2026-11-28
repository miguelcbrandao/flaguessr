import asyncio
import time

import flet as ft
from countries import load_countries, with_capitals
from game import new_game, next_country, flags_shown, answer, is_over, is_won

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
CHOICE_TEXT_SIZE = 18  # country names on the answer buttons
CHOICE_MAX_LINES = 2  # longer names are cut with "…" so every button keeps its size
QUESTION_SIZE = 26  # the country name asked about in Capitals mode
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
ANSWER_HEIGHT = 125  # fits the two-line end message at ANSWER_SIZE
GAP = 20  # space between elements on the game screen
HOME_GAP = 30  # space between title and buttons on the home screen
BUTTON_WIDTH = 240
BUTTON_HEIGHT = 56
HALF_BUTTON_WIDTH = (CONTENT_WIDTH - GAP) // 2  # two answer buttons share one row
CHOICE_HEIGHT = 72  # fits CHOICE_MAX_LINES lines at CHOICE_TEXT_SIZE
QUESTION_HEIGHT = 70  # fits a two-line country name at QUESTION_SIZE
CHOICE_PADDING = 6  # side padding inside answer buttons
CORNER_RADIUS = 12

# Opening fade-in. The wait is a guess at how long the font takes to load:
# raise it if the title still switches fonts on a slow phone.
FONT_LOAD_WAIT_S = 0.3
FADE_IN_MS = 400

# After an answer, how long the right/wrong colors stay before the next flag.
FEEDBACK_S = 0.5

# How many flags the player can choose in every mode (None = all countries).
FLAG_COUNT_OPTIONS = [10, 25, 50, 100, None]

# Every screen uses the same old-paper background (assets/images/parchment.jpg).
PARCHMENT = ft.BoxDecoration(
    image=ft.DecorationImage(src="images/parchment.jpg", fit=ft.BoxFit.COVER)
)


def button_style(color):
    # Leather-like look shared by every button; `color` is its fill.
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
        style=button_style(color),
    )


def choice_button(on_click):
    # An answer button: same size for every country; a name that doesn't fit in
    # CHOICE_MAX_LINES lines is shortened with "…" instead of growing the button.
    return ft.Button(
        content=ft.Text(
            "",
            size=CHOICE_TEXT_SIZE,
            weight=ft.FontWeight.BOLD,
            text_align=ft.TextAlign.CENTER,
            max_lines=CHOICE_MAX_LINES,
            overflow=ft.TextOverflow.ELLIPSIS,
        ),
        width=HALF_BUTTON_WIDTH,
        height=CHOICE_HEIGHT,
        on_click=on_click,
        style=choice_style(LEATHER),
    )


def choice_style(color):
    # Answer buttons use less side padding than the default, so long single words
    # ("Antananarivo", "Ouagadougou") fit on one line instead of breaking mid-word.
    style = button_style(color)
    style.padding = ft.Padding.symmetric(horizontal=CHOICE_PADDING, vertical=0)
    return style


def main(page: ft.Page):
    page.fonts = {MAIN_FONT: MAIN_FONT_FILE}
    page.theme = ft.Theme(font_family=MAIN_FONT)
    countries = load_countries()
    # Capitals mode only asks about countries that have a capital.
    capital_countries = with_capitals(countries)

    # Settings of the current mode, used by every new game until the mode changes.
    # They live here, not in game.py: which mode is picked is an interface choice.
    quiz = "flags"  # "flags": guess the country; "capitals": guess its capital
    unlimited_lives = False
    flag_count = None  # None = all countries
    capitals_unlimited = False  # the lives choice on the Capitals setup screen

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

    # Capitals mode: the country being asked about, under its flag.
    question_text = ft.Text(
        "", size=QUESTION_SIZE, weight=ft.FontWeight.BOLD, color=INK,
        text_align=ft.TextAlign.CENTER, max_lines=2, overflow=ft.TextOverflow.ELLIPSIS,
    )
    question_box = ft.Container(
        content=question_text, width=CONTENT_WIDTH, height=QUESTION_HEIGHT,
        alignment=ft.Alignment.CENTER, visible=False,
    )

    # End-of-game message ("You've won!" / "Game over" + score). Only shown at the end.
    answer_box = ft.Container(
        content=answer_text, width=CONTENT_WIDTH, height=ANSWER_HEIGHT, alignment=ft.Alignment.CENTER
    )

    # Four answer buttons in a 2x2 grid. game.py decides which countries they show
    # and where the correct one is; this only paints them.
    def choice_handler(index):
        # Each button needs its own async click handler that knows its position.
        async def on_click(e):
            await choose(index)
        return on_click

    choice_buttons = [choice_button(choice_handler(i)) for i in range(4)]
    choices_grid = ft.Column(
        width=CONTENT_WIDTH,  # lines up with the flag frame above it
        spacing=GAP,
        controls=[
            ft.Row(controls=choice_buttons[0:2], spacing=GAP, alignment=ft.MainAxisAlignment.CENTER),
            ft.Row(controls=choice_buttons[2:4], spacing=GAP, alignment=ft.MainAxisAlignment.CENTER),
        ],
    )

    # True while the right/wrong colors are on screen, so extra taps are ignored.
    showing_feedback = False

    def show_question():
        # Question phase: the flag plus one button per answer option.
        nonlocal showing_feedback
        showing_feedback = False
        flag_image.src = flag_src(game.current)
        question_text.value = game.current.name
        for button, country in zip(choice_buttons, game.choices):
            # The country's name (Flags) or its capital (Capitals).
            button.content.value = getattr(country, game.answer_field)
            button.style = choice_style(LEATHER)
            button.visible = True
        for button in choice_buttons[len(game.choices):]:
            button.visible = False

    def show_end():
        # End phase: hide the flag and options, show the result and "Play again".
        flag_box.visible = False  # hide the whole frame, not just the flag
        question_box.visible = False
        choices_grid.visible = False
        answer_box.visible = True
        button_restart.visible = True
        result = "You've won!" if is_won(game) else "Game over"
        answer_text.value = f"{result}\nScore: {game.score}"

    # async: Flet runs click handlers on its main loop, so time.sleep() would freeze
    # that loop and the feedback colors would never be sent to the screen.
    # `await asyncio.sleep()` waits while letting Flet draw them.
    async def choose(index):
        nonlocal showing_feedback
        if showing_feedback:
            return
        showing_feedback = True
        this_game = game
        picked = game.choices[index]
        answer(game, picked)

        # Feedback phase: the correct option turns green; a wrong pick turns red.
        for button, country in zip(choice_buttons, game.choices):
            if country == game.current:
                button.style = choice_style(MOSS)
            elif country == picked:
                button.style = choice_style(WAX_RED)
        update_status()
        page.update()
        await asyncio.sleep(FEEDBACK_S)

        # The player may have left (home or back) and started a new game meanwhile.
        if game is not this_game:
            return
        if is_over(game):
            show_end()
        else:
            next_country(game)
            show_question()
            update_status()
        # Flet skips its automatic end-of-handler redraw when the handler already
        # called page.update() (as above, for the feedback colors), so draw again.
        page.update()

    def reset_game():
        # Starts a new game with the current mode settings ("Play again" keeps them).
        nonlocal game
        if quiz == "capitals":
            game = new_game(
                capital_countries, unlimited_lives=unlimited_lives, flag_count=flag_count,
                answer_field="capital",
            )
        else:
            game = new_game(countries, unlimited_lives=unlimited_lives, flag_count=flag_count)
        next_country(game)
        update_status()
        flag_box.visible = True
        question_box.visible = quiz == "capitals"
        choices_grid.visible = True
        answer_box.visible = False
        button_restart.visible = False
        show_question()

    # Each mode has a route prefix: "/flags" (with lives), "/nolives" and "/capitals".
    # "<prefix>" is its setup screen, "<prefix>/game" its game screen.
    def start_game(unlimited, count, mode="flags"):
        nonlocal unlimited_lives, flag_count, quiz
        quiz = mode
        unlimited_lives = unlimited
        flag_count = count
        reset_game()
        if mode == "capitals":
            prefix = "/capitals"
        else:
            prefix = "/nolives" if unlimited else "/flags"
        page.navigate(f"{prefix}/game")

    def count_button(count, unlimited):
        # One button per option on a "how many flags?" screen.
        label = "All" if count is None else str(count)
        return styled_button(label, LEATHER, on_click=lambda: start_game(unlimited, count))

    # Capitals setup screen: pick lives (heart) or no lives (infinity), then how many.
    # The two lives buttons are created once so picking one can restyle both.
    def pick_capitals_lives(unlimited):
        nonlocal capitals_unlimited
        capitals_unlimited = unlimited
        capitals_lives_button.opacity = 0.45 if unlimited else 1
        capitals_no_lives_button.opacity = 1 if unlimited else 0.45

    capitals_lives_button = styled_button(
        "", LEATHER, on_click=lambda: pick_capitals_lives(False), width=HALF_BUTTON_WIDTH,
        icon=ft.Icons.FAVORITE,
    )
    capitals_no_lives_button = styled_button(
        "", LEATHER, on_click=lambda: pick_capitals_lives(True), width=HALF_BUTTON_WIDTH,
        icon=ft.Icons.ALL_INCLUSIVE,
    )
    capitals_lives_button.content.color = HEART_RED
    pick_capitals_lives(False)

    def capitals_count_button(count):
        # Reads capitals_unlimited when tapped, so it uses the latest lives choice.
        label = "All" if count is None else str(count)
        return styled_button(
            label, LEATHER, on_click=lambda: start_game(capitals_unlimited, count, "capitals")
        )

    def capitals_view():
        return ft.View(
            route="/capitals",
            decoration=PARCHMENT,
            bgcolor=ft.Colors.TRANSPARENT,
            appbar=app_bar("Capitals"),
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            vertical_alignment=ft.MainAxisAlignment.CENTER,
            spacing=GAP,
            controls=[
                ft.Text("Lives?", size=SUBTITLE_SIZE, weight=ft.FontWeight.BOLD, color=INK),
                ft.Row(
                    controls=[capitals_lives_button, capitals_no_lives_button],
                    spacing=GAP,
                    alignment=ft.MainAxisAlignment.CENTER,
                ),
                ft.Text("How many countries?", size=SUBTITLE_SIZE, weight=ft.FontWeight.BOLD, color=INK),
                *[capitals_count_button(count) for count in FLAG_COUNT_OPTIONS],
            ],
        )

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
                styled_button("Capitals", LEATHER, on_click=lambda: page.navigate("/capitals")),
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
        if page.route.startswith("/capitals"):
            page.views.append(capitals_view())

        # The game screen goes on top, for any mode. All use the same controls.
        if page.route in ("/flags/game", "/nolives/game", "/capitals/game"):
            if quiz == "capitals":
                title = "Capitals"
            else:
                title = "No lives" if unlimited_lives else "Flags"
            page.views.append(
                ft.View(
                    route=page.route,
                    decoration=PARCHMENT,
                    bgcolor=ft.Colors.TRANSPARENT,
                    appbar=app_bar(title),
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
                                    question_box,
                                    # Question/feedback phases show the choices;
                                    # the end phase shows the result and "Play again".
                                    choices_grid,
                                    answer_box,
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

    button_restart = styled_button("Play again", LEATHER, on_click=reset_game, visible=False)

    page.on_route_change = route_change
    page.on_view_pop = view_pop
    route_change()

    # Give the font time to load while the home is invisible, then fade it in.
    time.sleep(FONT_LOAD_WAIT_S)
    home_content.opacity = 1
    page.update()


ft.run(main, assets_dir="assets")
