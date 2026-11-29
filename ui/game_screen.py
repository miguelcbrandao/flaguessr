"""The game screen, shared by every mode.

Phases: question (flag + 4 options) -> feedback (green/red, plus ✓/✗ in colorblind
mode, for the player's chosen answer speed)
-> next question, or the end (face, result, score, record, "Play again").
game.py decides everything about the rules; this class only shows them.
"""

import asyncio

import flet as ft

from countries import for_level
from game import answer, flags_shown, is_over, is_won, new_game, next_country
from ui.theme import (
    ANSWER_SIZE, BEST_SIZE, CONGRATS_SIZE, CONTENT_WIDTH, CORNER_RADIUS, CREAM, FACE_SIZE,
    FLAG_HEIGHT, FLAG_WIDTH, FRAME_HEIGHT, FRAME_PADDING, FRAME_WIDTH, GAP,
    HEART_RED, HEART_SIZE, HEART_SPACING, INK, LABEL_SIZE, LEATHER, MOSS, NUMBER_FONT,
    PROGRESS_SIZE, QUESTION_HEIGHT, QUESTION_SIZE, RESULT_SIZE, SCORE_SIZE, WAX_RED,
    choice_style, heart_size,
)
from ui.widgets import ChoiceButton, flag_src, ink_text, screen, styled_button

CHOICES_SHOWN = 4  # answer buttons on screen (a 2x2 grid)


class GameScreen:
    def __init__(self, page, countries, capital_countries, store, preferences, on_home,
                 on_review):
        self.page = page
        self.preferences = preferences  # colorblind mode and answer speed (Settings)
        self.countries = countries  # Flags mode asks about these
        self.capital_countries = capital_countries  # Capitals mode only these
        self.store = store
        self.on_home = on_home
        self.on_review = on_review  # opens the "Review mistakes" screen

        self.settings = None  # the GameSettings of the game being played
        self.game = None
        self.recorded = False  # True once this game's score was checked for a record
        self.showing_feedback = False  # True while green/red is on screen: taps ignored

        self._build_status()
        self._build_question()
        self._build_end()

    # --- building the controls (once) -------------------------------------------------

    def _build_status(self):
        # Status bar: big score in a leather badge on the left; hearts (or an
        # infinity sign) on the right. Below it: "Best: 340" and progress "12/25".
        self.score_number = ft.Text(
            "0", size=SCORE_SIZE, weight=ft.FontWeight.BOLD, color=CREAM,
            font_family=NUMBER_FONT,
        )
        self.hearts = ft.Row(spacing=HEART_SPACING)
        self.status_bar = ft.Row(
            width=CONTENT_WIDTH,
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Row(
                    spacing=10,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ink_text("Score", LABEL_SIZE),
                        ft.Container(
                            content=self.score_number,
                            bgcolor=LEATHER,
                            border=ft.Border.all(2, INK),
                            border_radius=CORNER_RADIUS,
                            padding=ft.Padding.symmetric(horizontal=12, vertical=0),
                        ),
                    ],
                ),
                self.hearts,
            ],
        )
        self.best_text = ink_text("", BEST_SIZE, font_family=NUMBER_FONT)
        self.progress_text = ink_text("", PROGRESS_SIZE, font_family=NUMBER_FONT)
        self.progress_row = ft.Row(
            width=CONTENT_WIDTH,
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            controls=[self.best_text, self.progress_text],
        )

    def _build_question(self):
        # Flags have different proportions. A fixed box with fit=CONTAIN scales each
        # flag to fit inside it, so the flag's size never pushes the buttons around.
        self.flag_image = ft.Image(
            src="flags/br.svg", width=FLAG_WIDTH, height=FLAG_HEIGHT, fit=ft.BoxFit.CONTAIN
        )
        # The flag sits in a cream "frame", like a picture pinned to the map.
        self.flag_box = ft.Container(
            content=self.flag_image,
            width=FRAME_WIDTH,
            height=FRAME_HEIGHT,
            padding=FRAME_PADDING,
            alignment=ft.Alignment.CENTER,
            bgcolor=CREAM,
            border=ft.Border.all(3, INK),
            border_radius=8,
        )
        # Capitals mode: the country being asked about, under its flag.
        self.question_text = ink_text(
            "", QUESTION_SIZE, text_align=ft.TextAlign.CENTER, max_lines=2,
            overflow=ft.TextOverflow.ELLIPSIS,
        )
        self.question_box = ft.Container(
            content=self.question_text, width=CONTENT_WIDTH, height=QUESTION_HEIGHT,
            alignment=ft.Alignment.CENTER, visible=False,
        )
        # Four answer buttons in a 2x2 grid. game.py decides which countries they
        # show and where the correct one is; this only paints them.
        self.choice_buttons = [ChoiceButton(self._choice_handler(i)) for i in range(CHOICES_SHOWN)]
        self.choices_grid = ft.Column(
            width=CONTENT_WIDTH,  # lines up with the flag frame above it
            spacing=GAP,
            controls=[
                ft.Row(controls=self.choice_buttons[0:2], spacing=GAP,
                       alignment=ft.MainAxisAlignment.CENTER),
                ft.Row(controls=self.choice_buttons[2:4], spacing=GAP,
                       alignment=ft.MainAxisAlignment.CENTER),
            ],
        )

    def _build_end(self):
        # End screen: a face, "Congratulations!" (wins only), the result, the score
        # and the record line ("New record!" or "Best: 340").
        self.end_face = ft.Icon(ft.Icons.SENTIMENT_VERY_SATISFIED, size=FACE_SIZE)
        self.congrats_text = ink_text(
            "Congratulations!", CONGRATS_SIZE, text_align=ft.TextAlign.CENTER
        )
        self.result_text = ink_text("", RESULT_SIZE, text_align=ft.TextAlign.CENTER)
        self.score_text = ink_text("", ANSWER_SIZE, text_align=ft.TextAlign.CENTER)
        self.end_best_text = ink_text("", BEST_SIZE, text_align=ft.TextAlign.CENTER)
        self.end_box = ft.Container(
            width=CONTENT_WIDTH,
            alignment=ft.Alignment.CENTER,
            visible=False,
            content=ft.Column(
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=8,
                controls=[
                    self.end_face, self.congrats_text, self.result_text,
                    self.score_text, self.end_best_text,
                ],
            ),
        )
        self.restart_button = styled_button("Play again", on_click=self.restart, visible=False)
        # After the game: "Review mistakes" when there were any, else just a label.
        self.review_button = styled_button(
            "Review mistakes", on_click=lambda: self.on_review(), visible=False
        )
        self.no_mistakes_text = ink_text(
            "No mistakes!", BEST_SIZE, color=MOSS, visible=False
        )

    def _choice_handler(self, index):
        # Each button needs its own async click handler that knows its position.
        async def on_click(e):
            await self.choose(index)
        return on_click

    # --- game flow --------------------------------------------------------------------

    def start(self, settings):
        """Start a new game with these settings. "Play again" reuses them."""
        self.settings = settings
        self.restart()

    def restart(self):
        settings = self.settings
        # Questions and wrong options both come from the chosen level's countries.
        if settings.mode == "capitals":
            pool, answer_field = self.capital_countries, "capital"
        else:
            pool, answer_field = self.countries, "name"
        self.game = new_game(
            for_level(pool, settings.level),
            unlimited_lives=settings.unlimited_lives,
            flag_count=settings.flag_count,
            answer_field=answer_field,
        )
        self.recorded = False
        next_country(self.game)
        self.flag_box.visible = True
        self.question_box.visible = settings.mode == "capitals"
        self.choices_grid.visible = True
        self.end_box.visible = False
        self.restart_button.visible = False
        self.review_button.visible = False
        self.no_mistakes_text.visible = False
        self.show_question()
        self.update_status()

    async def record(self):
        """Check this game's score against its record, once per game (at the end, or
        when the player leaves in the middle). True if it set a new record."""
        if self.recorded or self.game is None:
            return False
        self.recorded = True
        return await self.store.submit(self.settings, self.game.score)

    # async: Flet runs click handlers on its main loop, so time.sleep() would freeze
    # that loop and the feedback colors would never reach the screen.
    # `await asyncio.sleep()` waits while letting Flet draw them.
    async def choose(self, index):
        if self.showing_feedback:
            return
        self.showing_feedback = True
        game = self.game
        picked = game.choices[index]
        answer(game, picked)

        # Feedback phase: the correct option turns green; a wrong pick turns red.
        # In colorblind mode they also get a ✓ / ✗, since green and red can look alike.
        colorblind = self.preferences.colorblind
        for button, country in zip(self.choice_buttons, game.choices):
            if country == game.current:
                button.style = choice_style(MOSS)
                if colorblind:
                    button.show_mark(ft.Icons.CHECK)
            elif country == picked:
                button.style = choice_style(WAX_RED)
                if colorblind:
                    button.show_mark(ft.Icons.CLOSE)
        self.update_status()
        self.page.update()
        await asyncio.sleep(self.preferences.feedback_seconds)

        # The player may have left (home or back) and started a new game meanwhile.
        if self.game is not game:
            return
        if is_over(game):
            self.show_end(await self.record())
        else:
            next_country(game)
            self.show_question()
            self.update_status()
        # Flet skips its automatic end-of-handler redraw when the handler already
        # called page.update() (as above, for the feedback colors), so draw again.
        self.page.update()

    # --- painting the phases ----------------------------------------------------------

    def update_status(self):
        """The only place that turns score/lives/progress/record into what's on screen."""
        game = self.game
        self.score_number.value = str(game.score)
        if game.lives is None:
            self.hearts.controls = [
                ft.Icon(ft.Icons.ALL_INCLUSIVE, color=INK, size=HEART_SIZE + 8)
            ]
        else:
            size = heart_size(game.lives)
            self.hearts.controls = [
                ft.Icon(ft.Icons.FAVORITE, color=HEART_RED, size=size)
                for _ in range(game.lives)
            ]
        self.progress_text.value = f"{flags_shown(game)}/{game.total}"
        best = self.store.best(self.settings)
        self.best_text.value = f"Best: {best}" if best else ""

    def show_question(self):
        # Question phase: the flag plus one button per answer option.
        self.showing_feedback = False
        game = self.game
        self.flag_image.src = flag_src(game.current)
        self.question_text.value = game.current.name
        for button, country in zip(self.choice_buttons, game.choices):
            # The country's name (Flags) or its capital (Capitals).
            button.label.value = getattr(country, game.answer_field)
            button.style = choice_style(LEATHER)
            button.show_mark(None)
            button.visible = True
        for button in self.choice_buttons[len(game.choices):]:
            button.visible = False

    def show_end(self, new_record):
        # End phase: hide the flag and options, show the result and "Play again".
        self.flag_box.visible = False
        self.question_box.visible = False
        self.choices_grid.visible = False
        self.end_box.visible = True
        self.restart_button.visible = True
        had_mistakes = bool(self.game.mistakes)
        self.review_button.visible = had_mistakes
        self.no_mistakes_text.visible = not had_mistakes
        won = is_won(self.game)
        self.end_face.icon = (
            ft.Icons.SENTIMENT_VERY_SATISFIED if won else ft.Icons.SENTIMENT_DISSATISFIED
        )
        self.end_face.color = MOSS if won else WAX_RED
        self.congrats_text.visible = won
        self.result_text.value = "You've won!" if won else "Game over"
        self.score_text.value = f"Score: {self.game.score}"
        if new_record:
            self.end_best_text.value = "New record!"
            self.end_best_text.color = MOSS
        else:
            best = self.store.best(self.settings)
            self.end_best_text.value = f"Best: {best}" if best else ""
            self.end_best_text.color = INK

    def view(self, route):
        title = "Capitals" if self.settings.mode == "capitals" else "Flags"
        return screen(
            route,
            [
                ft.SafeArea(
                    content=ft.Column(
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=GAP,
                        controls=[
                            self.status_bar,
                            self.progress_row,
                            self.flag_box,
                            self.question_box,
                            # Question/feedback phases show the choices;
                            # the end phase shows the result and "Play again".
                            self.choices_grid,
                            self.end_box,
                            self.restart_button,
                            self.review_button,
                            self.no_mistakes_text,
                        ],
                    )
                )
            ],
            title=title,
            on_home=self.on_home,
        )
