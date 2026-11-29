import asyncio

import flet as ft
from countries import load_countries, with_capitals, for_level
from records import record_key, is_new_record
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
ANSWER_SIZE = 30  # "Score: 120" on the end screen
RESULT_SIZE = 48  # "Game over" / "You've won!" on the end screen
CONGRATS_SIZE = 30  # "Congratulations!" above "You've won!"
FACE_SIZE = 110  # the happy / sad face on the end screen
BEST_SIZE = 20  # "Best: 340" during the game and under the score at the end
TROPHY_SIZE = 18  # the small trophy next to a record on the setup screens
RECORD_LABEL_WIDTH = 64  # the record label beside each count button
RECORD_LABEL_SPACING = 8
COUNT_BUTTON_WIDTH = 200  # narrower than BUTTON_WIDTH so button + labels fit a phone
BUTTON_TEXT_SIZE = 24
SUBTITLE_SIZE = 32
LABEL_SIZE = 20
SCORE_SIZE = 36
PROGRESS_SIZE = 20
BUTTON_ICON_SIZE = 34
CHOICE_TEXT_SIZE = 18  # country names on the answer buttons
CHOICE_MAX_LINES = 2  # longer names are cut with "…" so every button keeps its size
QUESTION_SIZE = 26  # the country name asked about in Capitals mode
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
BUTTON_WIDTH = 240
BUTTON_HEIGHT = 56
HALF_BUTTON_WIDTH = (CONTENT_WIDTH - GAP) // 2  # two answer buttons share one row
THIRD_BUTTON_WIDTH = (CONTENT_WIDTH - 2 * GAP) // 3  # three level buttons share one row
SETUP_GAP = 14  # tighter than GAP so the setup screens fit a phone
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

# Difficulty levels on the setup screens (which tiers each one uses: countries.py).
LEVEL_LABELS = {1: "Easy", 2: "Medium", 3: "Hard"}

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
    icon=None,
):
    # One place defines how every button looks, so all screens stay consistent.
    # icon: the button shows only that icon (label is unused).
    if icon:
        content = ft.Icon(icon, size=BUTTON_ICON_SIZE)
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


def option_button(label, on_click, width):
    # A narrow setup button (Easy / Medium / Hard): smaller text and padding than
    # styled_button so three fit in one row.
    return ft.Button(
        content=ft.Text(label, size=CHOICE_TEXT_SIZE, weight=ft.FontWeight.BOLD),
        width=width,
        height=BUTTON_HEIGHT,
        on_click=on_click,
        style=choice_style(LEATHER),
    )


async def main(page: ft.Page):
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
    # The lives choice on each mode's setup screen (False = lives, True = no lives).
    # Each screen remembers its own, so switching modes doesn't reset the other.
    lives_choice = {"flags": False, "capitals": False}
    # The level chosen on each setup screen (1 = Easy, 2 = Medium, 3 = Hard).
    level_choice = {"flags": 1, "capitals": 1}
    level = 1  # the level of the game being played

    # High scores: one per setup (see records.py), kept on the device by Flet's
    # SharedPreferences and mirrored in `records` so screens can read them instantly.
    prefs = ft.SharedPreferences()
    records = {}
    game_recorded = False  # True once the current game's score was checked/saved

    def current_best():
        return records.get(record_key(quiz, level, flag_count, unlimited_lives))

    async def save_record():
        """Check the current game's score against its record, once per game.
        Returns True when it set a new record."""
        nonlocal game_recorded
        if game_recorded:
            return False
        game_recorded = True
        key = record_key(quiz, level, flag_count, unlimited_lives)
        if not is_new_record(game.score, records.get(key)):
            return False
        records[key] = game.score
        await prefs.set(key, game.score)
        return True

    game = new_game(countries)
    country = next_country(game)
    # End screen pieces: a face, "Congratulations!" (only on a win), the result and the score.
    end_face = ft.Icon(ft.Icons.SENTIMENT_VERY_SATISFIED, size=FACE_SIZE)
    congrats_text = ft.Text(
        "Congratulations!", size=CONGRATS_SIZE, weight=ft.FontWeight.BOLD, color=INK,
        text_align=ft.TextAlign.CENTER,
    )
    result_text = ft.Text(
        "", size=RESULT_SIZE, weight=ft.FontWeight.BOLD, color=INK, text_align=ft.TextAlign.CENTER
    )
    answer_text = ft.Text(
        "", size=ANSWER_SIZE, weight=ft.FontWeight.BOLD, color=INK, text_align=ft.TextAlign.CENTER
    )
    end_best_text = ft.Text(
        "", size=BEST_SIZE, weight=ft.FontWeight.BOLD, color=INK, text_align=ft.TextAlign.CENTER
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
    hearts = ft.Row(spacing=HEART_SPACING)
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
    best_text = ft.Text(
        "", size=BEST_SIZE, weight=ft.FontWeight.BOLD, color=INK, font_family=NUMBER_FONT
    )
    progress_row = ft.Row(
        width=CONTENT_WIDTH,
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        controls=[best_text, progress_text],
    )

    def update_status():
        # The only place that turns score/lives/progress into what's on screen.
        score_number.value = str(game.score)
        if game.lives is None:
            hearts.controls = [ft.Icon(ft.Icons.ALL_INCLUSIVE, color=INK, size=HEART_SIZE + 8)]
        else:
            size = heart_size(game.lives)
            hearts.controls = [
                ft.Icon(ft.Icons.FAVORITE, color=HEART_RED, size=size)
                for _ in range(game.lives)
            ]
        progress_text.value = f"{flags_shown(game)}/{game.total}"
        best = current_best()
        best_text.value = f"Best: {best}" if best else ""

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

    # End-of-game message. Only shown at the end, when the flag and options are hidden.
    answer_box = ft.Container(
        width=CONTENT_WIDTH,
        alignment=ft.Alignment.CENTER,
        content=ft.Column(
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=8,
            controls=[end_face, congrats_text, result_text, answer_text, end_best_text],
        ),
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

    def show_end(new_record):
        # End phase: hide the flag and options, show the result and "Play again".
        flag_box.visible = False  # hide the whole frame, not just the flag
        question_box.visible = False
        choices_grid.visible = False
        answer_box.visible = True
        button_restart.visible = True
        won = is_won(game)
        end_face.icon = ft.Icons.SENTIMENT_VERY_SATISFIED if won else ft.Icons.SENTIMENT_DISSATISFIED
        end_face.color = MOSS if won else WAX_RED
        congrats_text.visible = won
        result_text.value = "You've won!" if won else "Game over"
        answer_text.value = f"Score: {game.score}"
        best = current_best()
        if new_record:
            end_best_text.value = "New record!"
            end_best_text.color = MOSS
        else:
            end_best_text.value = f"Best: {best}" if best else ""
            end_best_text.color = INK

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
            show_end(await save_record())
        else:
            next_country(game)
            show_question()
            update_status()
        # Flet skips its automatic end-of-handler redraw when the handler already
        # called page.update() (as above, for the feedback colors), so draw again.
        page.update()

    def reset_game():
        # Starts a new game with the current mode settings ("Play again" keeps them).
        nonlocal game, game_recorded
        game_recorded = False
        # Questions and wrong options both come from the chosen level's countries.
        if quiz == "capitals":
            game = new_game(
                for_level(capital_countries, level), unlimited_lives=unlimited_lives,
                flag_count=flag_count, answer_field="capital",
            )
        else:
            game = new_game(
                for_level(countries, level), unlimited_lives=unlimited_lives,
                flag_count=flag_count,
            )
        next_country(game)
        update_status()
        flag_box.visible = True
        question_box.visible = quiz == "capitals"
        choices_grid.visible = True
        answer_box.visible = False
        button_restart.visible = False
        show_question()

    # Each mode has a route prefix: "/flags" and "/capitals".
    # "<prefix>" is its setup screen, "<prefix>/game" its game screen.
    def start_game(mode, count):
        nonlocal unlimited_lives, flag_count, quiz, level
        quiz = mode
        unlimited_lives = lives_choice[mode]
        level = level_choice[mode]
        flag_count = count
        reset_game()
        page.navigate(f"/{mode}/game")

    # Count rows: the "25" button with its record in a label beside it ("🏆 180").
    # An empty space of the same width on the other side keeps the buttons centered.
    # Created once per mode so changing the level or lives can update the records.
    count_rows = {}
    record_labels = {}

    def count_row(mode, count):
        # The button starts the game with whatever lives and level are selected when tapped.
        label = "All" if count is None else str(count)
        button = styled_button(
            label, LEATHER, on_click=lambda: start_game(mode, count), width=COUNT_BUTTON_WIDTH
        )
        record = ft.Row(
            width=RECORD_LABEL_WIDTH,
            spacing=4,
            visible=False,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Icon(ft.Icons.EMOJI_EVENTS, size=TROPHY_SIZE, color=INK),
                ft.Text(
                    "", size=TROPHY_SIZE, weight=ft.FontWeight.BOLD, color=INK,
                    font_family=NUMBER_FONT,
                ),
            ],
        )
        record_labels[mode][count] = record
        return ft.Row(
            alignment=ft.MainAxisAlignment.CENTER,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=RECORD_LABEL_SPACING,
            controls=[
                ft.Container(width=RECORD_LABEL_WIDTH),  # balances the label on the right
                button,
                # The label keeps its width even when hidden, so buttons never shift.
                ft.Container(width=RECORD_LABEL_WIDTH, content=record),
            ],
        )

    def refresh_records(mode):
        # Show, beside each count button, the record for the level and lives now selected.
        if mode not in count_rows:
            return
        for count, record in record_labels[mode].items():
            best = records.get(record_key(mode, level_choice[mode], count, lives_choice[mode]))
            record.visible = bool(best)
            record.controls[1].value = str(best) if best else ""

    for mode in ("flags", "capitals"):
        record_labels[mode] = {}
        count_rows[mode] = [count_row(mode, count) for count in FLAG_COUNT_OPTIONS]

    # Setup screens: pick lives (heart) or no lives (infinity), then how many.
    # Each mode's two lives buttons are created once, so picking one can fade the other.
    lives_buttons = {}

    def pick_lives(mode, unlimited):
        lives_choice[mode] = unlimited
        with_lives, without_lives = lives_buttons[mode]
        with_lives.opacity = 0.45 if unlimited else 1
        without_lives.opacity = 1 if unlimited else 0.45
        refresh_records(mode)

    def lives_handler(mode, unlimited):
        # A zero-argument handler. (A `lambda m=mode: ...` would not work: Flet sees
        # one parameter and passes the click event into it, replacing `m`.)
        return lambda: pick_lives(mode, unlimited)

    for mode in ("flags", "capitals"):
        with_lives = styled_button(
            "", LEATHER, on_click=lives_handler(mode, False), width=HALF_BUTTON_WIDTH,
            icon=ft.Icons.FAVORITE,
        )
        with_lives.content.color = HEART_RED
        without_lives = styled_button(
            "", LEATHER, on_click=lives_handler(mode, True), width=HALF_BUTTON_WIDTH,
            icon=ft.Icons.ALL_INCLUSIVE,
        )
        lives_buttons[mode] = (with_lives, without_lives)
        pick_lives(mode, False)

    # Level buttons (Easy / Medium / Hard), created once per mode like the lives ones.
    level_buttons = {}

    def pick_level(mode, chosen):
        level_choice[mode] = chosen
        for number, button in level_buttons[mode].items():
            button.opacity = 1 if number == chosen else 0.45
        refresh_records(mode)

    def level_handler(mode, chosen):
        return lambda: pick_level(mode, chosen)  # zero-argument, see lives_handler

    for mode in ("flags", "capitals"):
        level_buttons[mode] = {
            number: option_button(label, level_handler(mode, number), THIRD_BUTTON_WIDTH)
            for number, label in LEVEL_LABELS.items()
        }
        pick_level(mode, 1)

    def setup_view(mode, title, count_question):
        return ft.View(
            route=f"/{mode}",
            decoration=PARCHMENT,
            bgcolor=ft.Colors.TRANSPARENT,
            appbar=app_bar(title),
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            vertical_alignment=ft.MainAxisAlignment.CENTER,
            spacing=SETUP_GAP,
            controls=[
                ft.Text("Level?", size=SUBTITLE_SIZE, weight=ft.FontWeight.BOLD, color=INK),
                ft.Row(
                    controls=list(level_buttons[mode].values()),
                    spacing=GAP,
                    alignment=ft.MainAxisAlignment.CENTER,
                ),
                ft.Text("Lives?", size=SUBTITLE_SIZE, weight=ft.FontWeight.BOLD, color=INK),
                ft.Row(
                    controls=list(lives_buttons[mode]),
                    spacing=GAP,
                    alignment=ft.MainAxisAlignment.CENTER,
                ),
                ft.Text(count_question, size=SUBTITLE_SIZE, weight=ft.FontWeight.BOLD, color=INK),
                *count_rows[mode],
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
                styled_button("Flags", LEATHER, on_click=lambda: page.navigate("/flags")),
                styled_button("Capitals", LEATHER, on_click=lambda: page.navigate("/capitals")),
            ],
        ),
    )

    game_routes = ("/flags/game", "/capitals/game")
    shown_route = "/"  # the route on screen before this change

    async def route_change():
        nonlocal shown_route
        # Leaving a game in the middle (home or back) still counts for the record.
        if shown_route in game_routes and page.route not in game_routes:
            await save_record()
            refresh_records(quiz)
        shown_route = page.route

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

        # Each mode's setup screen sits on top of home, so the back gesture from
        # its game returns there, and from there returns home.
        if page.route.startswith("/flags"):
            page.views.append(setup_view("flags", "Flags", "How many flags?"))
        if page.route.startswith("/capitals"):
            page.views.append(setup_view("capitals", "Capitals", "How many countries?"))

        # The game screen goes on top, for any mode. All use the same controls.
        if page.route in game_routes:
            title = "Capitals" if quiz == "capitals" else "Flags"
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
    await route_change()

    # Load the saved records into `records` (keys like "best.flags.3.25.lives").
    for key in await prefs.get_keys("best."):
        value = await prefs.get(key)
        if isinstance(value, int):
            records[key] = value
    for mode in ("flags", "capitals"):
        refresh_records(mode)

    # Give the font time to load while the home is invisible, then fade it in.
    await asyncio.sleep(FONT_LOAD_WAIT_S)
    home_content.opacity = 1
    page.update()


ft.run(main, assets_dir="assets")
