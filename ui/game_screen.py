"""The game screen, shared by every mode.

Phases: question (flag + 4 options) -> feedback (green/red, plus ✓/✗ in colorblind
mode, for the player's chosen answer speed)
-> next question, or the end (face, result, score, record, "Play again").
game.py decides everything about the rules; this class only shows them.
"""

import asyncio

import flet as ft

from countries import game_pool
from game import (
    MODES, answer, flags_shown, is_over, is_won, new_game, new_practice, next_country,
)
from i18n import t
from ui.settings import PRACTICE
from ui.theme import (
    ANSWER_SIZE, BEST_SIZE, CHOICES_FADE_MS, CONGRATS_SIZE, CONTENT_WIDTH,
    CORNER_RADIUS, FACE_SIZE, FLAG_HEIGHT, FLAG_OUT_MS, FLAG_PARK_MS, FLAG_SLIDE_MS,
    FLAG_START_OFFSET, FLAG_WIDTH, FRAME_HEIGHT, FRAME_NAME_SIZE, FRAME_PADDING,
    FRAME_WIDTH, GAP, HEART_SIZE, HEART_SPACING, LABEL_SIZE, NUMBER_FONT, PROGRESS_SIZE,
    PULSE_MS, PULSE_SCALE, QUESTION_HEIGHT, QUESTION_SIZE, RESULT_SIZE, SCORE_SIZE,
    SHAKE_MS, SHAKE_STEPS, choice_style, heart_size, palette,
)
from ui.widgets import ChoiceButton, flag_src, ink_text, screen, styled_button

CHOICES_SHOWN = 4  # answer buttons on screen (a 2x2 grid)


class GameScreen:
    def __init__(self, page, pools, store, progress, mistakes, preferences, on_home,
                 on_review):
        self.page = page
        self.preferences = preferences  # colorblind mode and answer speed (Settings)
        self.pools = pools  # mode -> the countries it asks about (Capitals: with a capital)
        self.store = store
        self.progress = progress  # remembers every flag guessed right (Progress screen)
        self.mistakes = mistakes  # the flags still missed, per mode (Practice)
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
            "0", size=SCORE_SIZE, weight=ft.FontWeight.BOLD, color=palette.on_primary,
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
                        ink_text(t("game.score"), LABEL_SIZE),
                        ft.Container(
                            content=self.score_number,
                            bgcolor=palette.primary,
                            border=ft.Border.all(2, palette.border),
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
        # The next flag, loaded early in an invisible 1x1 image so it's ready
        # (no blank frame) when its turn comes.
        self.prefetch_image = ft.Image(src="flags/br.png", width=1, height=1, opacity=0)
        self.progress_row = ft.Row(
            width=CONTENT_WIDTH,
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            controls=[self.best_text, self.prefetch_image, self.progress_text],
        )

    def _build_question(self):
        # Flags have different proportions. A fixed box with fit=CONTAIN scales each
        # flag to fit inside it, so the flag's size never pushes the buttons around.
        self.flag_image = ft.Image(
            src="flags/br.png", width=FLAG_WIDTH, height=FLAG_HEIGHT, fit=ft.BoxFit.CONTAIN
        )
        # Flag Match shows the country's name in the frame instead of a flag, so
        # it gets the same place, size and slide-in animation.
        self.frame_name = ink_text(
            "", FRAME_NAME_SIZE, text_align=ft.TextAlign.CENTER, max_lines=3,
            overflow=ft.TextOverflow.ELLIPSIS,
        )
        # The flag sits in a cream "frame", like a picture pinned to the map.
        self.flag_box = ft.Container(
            content=self.flag_image,
            width=FRAME_WIDTH,
            height=FRAME_HEIGHT,
            padding=FRAME_PADDING,
            alignment=ft.Alignment.CENTER,
            bgcolor=palette.surface,
            border=ft.Border.all(3, palette.border),
            border_radius=8,
        )
        self.flag_slide = ft.Animation(FLAG_SLIDE_MS, ft.AnimationCurve.EASE_OUT)
        self.flag_out = ft.Animation(FLAG_OUT_MS, ft.AnimationCurve.EASE_IN)
        self.flag_park = ft.Animation(FLAG_PARK_MS)
        self.choices_fade = ft.Animation(CHOICES_FADE_MS, ft.AnimationCurve.EASE_IN)
        # Flag and options always animate; each step below only picks the duration.
        self.flag_box.animate_offset = self.flag_slide
        self.flag_box.animate_opacity = self.flag_slide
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
            animate_opacity=ft.Animation(CHOICES_FADE_MS, ft.AnimationCurve.EASE_IN),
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
            t("game.congrats"), CONGRATS_SIZE, text_align=ft.TextAlign.CENTER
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
        self.restart_button = styled_button(t("game.play_again"), on_click=self.restart, visible=False)
        # After the game: "Review mistakes" when there were any, else just a label.
        self.review_button = styled_button(
            t("game.review"), on_click=lambda: self.on_review(), visible=False
        )
        self.no_mistakes_text = ink_text(
            t("game.no_mistakes"), BEST_SIZE, color=palette.correct, visible=False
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
        if settings.mode == PRACTICE:
            # Every stored mistake, each in its own mode. Wrong options may be any
            # country (make_choices skips those without a capital in Capitals).
            questions = [
                (mode, country) for mode in MODES for country in self.pools[mode]
                if country.code in self.mistakes.known(mode)
            ]
            if not questions:  # "Play again" after fixing every mistake
                self.on_home()
                return
            self.game = new_practice(questions, self.pools["flags"])
        else:
            # Questions and wrong options both come from the countries of the ticked
            # difficulties (and of the continent, if one was chosen).
            self.game = new_game(
                game_pool(self.pools[settings.mode], settings.tiers, settings.region),
                unlimited_lives=settings.unlimited_lives,
                flag_count=settings.flag_count,
                mode=settings.mode,
            )
        self.recorded = False
        next_country(self.game)
        self.flag_box.visible = True
        self.choices_grid.visible = True
        self.end_box.visible = False
        self.restart_button.visible = False
        self.review_button.visible = False
        self.no_mistakes_text.visible = False
        self.show_question()
        self.update_status()
        # The first flag slides in too, once the screen is showing.
        self.flag_box.opacity = 0
        self.choices_grid.opacity = 0
        self.page.run_task(self._enter_question)

    async def record(self):
        """Check this game's score against its record, once per game (at the end, or
        when the player leaves in the middle). True if it set a new record."""
        if self.recorded or self.game is None or self.settings.mode == PRACTICE:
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
        correct = answer(game, picked)

        # Feedback phase: the correct option turns green; a wrong pick turns red.
        # In colorblind mode they also get a ✓ / ✗, since green and red can look alike.
        colorblind = self.preferences.colorblind
        for button, country in zip(self.choice_buttons, game.choices):
            if country == game.current:
                button.style = choice_style(palette.correct)
                if colorblind:
                    button.show_mark(ft.Icons.CHECK)
            elif country == picked:
                button.style = choice_style(palette.wrong)
                if colorblind:
                    button.show_mark(ft.Icons.CLOSE)
        self.update_status()
        self.page.update()
        # The colors stay for the chosen answer speed, while the right answer pulses
        # and a wrong pick shakes.
        animations = [asyncio.sleep(self.preferences.feedback_seconds)]
        # Saved meanwhile: a right answer counts for Progress and leaves the mistakes
        # to practice; a wrong one joins them.
        mode, code = game.mode, game.current.code
        if correct:
            animations += [self.progress.add(mode, code), self.mistakes.remove(mode, code)]
        else:
            animations.append(self.mistakes.add(mode, code))
        for button, country in zip(self.choice_buttons, game.choices):
            if country == game.current:
                animations.append(self._pulse(button))
            elif country == picked:
                animations.append(self._shake(button))
        await asyncio.gather(*animations)

        # The player may have left (home or back) and started a new game meanwhile.
        if self.game is not game:
            return
        if is_over(game):
            self.show_end(await self.record())
        else:
            await self._leave_question()  # the old flag slides out first
            next_country(game)
            self.show_question()  # changes flag and names while they're invisible
            self.update_status()
            await self._enter_question()
        # Flet skips its automatic end-of-handler redraw when the handler already
        # called page.update() (as above, for the feedback colors), so draw again.
        self.page.update()

    # --- animations -------------------------------------------------------------------

    # A question changes in three steps, so the old flag is never seen jumping and
    # the new one is never seen loading:
    #   1. leave: the old flag slides out to the left and fades; options fade.
    #   2. park:  while invisible, the flag box moves (instantly) to the right edge
    #             and gets the new flag, already loaded by prefetch_image.
    #   3. enter: the new flag slides in from the right; options fade in.

    async def _leave_question(self):
        self.flag_box.animate_offset = self.flag_out
        self.flag_box.animate_opacity = self.flag_out
        self.flag_box.offset = ft.Offset(-FLAG_START_OFFSET, 0)
        self.flag_box.opacity = 0
        self.choices_grid.opacity = 0
        self.page.update()
        await asyncio.sleep(FLAG_OUT_MS / 1000)

    async def _enter_question(self):
        # Park (invisible, so the move can't be seen even if it isn't instant).
        self.flag_box.animate_offset = self.flag_park
        self.flag_box.opacity = 0
        self.flag_box.offset = ft.Offset(FLAG_START_OFFSET, 0)
        self.page.update()
        await asyncio.sleep(0.05)
        # Enter.
        self.flag_box.animate_offset = self.flag_slide
        self.flag_box.animate_opacity = self.flag_slide
        self.flag_box.offset = ft.Offset(0, 0)
        self.flag_box.opacity = 1
        self.choices_grid.opacity = 1
        self.page.update()

    async def _pulse(self, button):
        button.scale = PULSE_SCALE
        self.page.update()
        await asyncio.sleep(PULSE_MS / 1000)
        button.scale = 1
        self.page.update()

    async def _shake(self, button):
        for step in SHAKE_STEPS:
            button.offset = ft.Offset(step, 0)
            self.page.update()
            await asyncio.sleep(SHAKE_MS / 1000)

    # --- painting the phases ----------------------------------------------------------

    def update_status(self):
        """The only place that turns score/lives/progress/record into what's on screen."""
        game = self.game
        self.score_number.value = str(game.score)
        if game.lives is None:
            self.hearts.controls = [
                ft.Icon(ft.Icons.ALL_INCLUSIVE, color=palette.text_primary, size=HEART_SIZE + 8)
            ]
        else:
            size = heart_size(game.lives)
            self.hearts.controls = [
                ft.Icon(ft.Icons.FAVORITE, color=palette.heart, size=size)
                for _ in range(game.lives)
            ]
        self.progress_text.value = f"{flags_shown(game)}/{game.total}"
        best = self.store.best(self.settings)
        self.best_text.value = t("game.best", best=best) if best else ""

    def show_question(self):
        # Question phase: the flag (or, in Flag Match, the name) plus one button
        # per answer option. The look follows the question's mode, which can change
        # from one question to the next in Practice.
        self.showing_feedback = False
        game = self.game
        match = game.mode == "match"  # a name to read, flags to pick
        self.flag_box.content = self.frame_name if match else self.flag_image
        self.question_box.visible = game.mode == "capitals"
        self.flag_image.src = flag_src(game.current)
        self.frame_name.value = game.current.name
        if game.remaining and not match:  # next_country() takes from the end
            self.prefetch_image.src = flag_src(game.remaining[-1])
        self.question_text.value = game.current.name
        for button, country in zip(self.choice_buttons, game.choices):
            # A flag (Flag Match), or the country's name or capital.
            if match:
                button.show(flag=flag_src(country))
            else:
                button.show(text=getattr(country, game.answer_field))
            button.style = choice_style()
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
        self.end_face.color = palette.correct if won else palette.wrong
        self.congrats_text.visible = won
        self.result_text.value = t("game.won") if won else t("game.over")
        self.score_text.value = t("game.final_score", score=self.game.score)
        if new_record:
            self.end_best_text.value = t("game.new_record")
            self.end_best_text.color = palette.correct
        else:
            best = self.store.best(self.settings)
            self.end_best_text.value = t("game.best", best=best) if best else ""
            self.end_best_text.color = palette.text_primary

    def view(self, route):
        title = t(f"mode.{self.settings.mode}")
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
