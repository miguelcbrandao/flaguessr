import asyncio
from datetime import date

import flet as ft

from countries import game_pool
from daily import daily_questions
from game import (
    MODES, answer, flags_shown, is_over, is_won, new_game, new_mixed_game, next_country,
)
from i18n import t
from ui.settings import DAILY, PRACTICE
from ui.theme import (
    ANSWER_SIZE, BEST_SIZE, CHOICES_FADE_MS, CONGRATS_SIZE, CONTENT_WIDTH,
    CORNER_RADIUS, FACE_SIZE, FLAG_HEIGHT, FLAG_OUT_MS, FLAG_PARK_MS, FLAG_SLIDE_MS,
    FLAG_START_OFFSET, FLAG_WIDTH, FRAME_HEIGHT, FRAME_NAME_SIZE, FRAME_PADDING,
    FRAME_WIDTH, GAP, HEART_SIZE, HEART_SPACING, LABEL_SIZE, NUMBER_FONT, PROGRESS_SIZE,
    PULSE_MS, PULSE_SCALE, QUESTION_HEIGHT, QUESTION_SIZE, RESULT_SIZE, SCORE_SIZE,
    SHAKE_MS, SHAKE_STEPS, choice_style, heart_size, palette,
)
from ui.widgets import ChoiceButton, flag_src, ink_text, screen, styled_button

CHOICES_SHOWN = 4


class GameScreen:
    def __init__(self, page, pools, store, progress, mistakes, daily, preferences, on_home,
                 on_review):
        self.page = page
        self.preferences = preferences
        self.pools = pools
        self.store = store
        self.progress = progress
        self.mistakes = mistakes
        self.daily = daily
        self.day = None
        self.on_home = on_home
        self.on_review = on_review

        self.settings = None
        self.game = None
        self.recorded = False
        self.showing_feedback = False

        self._build_status()
        self._build_question()
        self._build_end()

    def _build_status(self):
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
        self.prefetch_image = ft.Image(src="flags/br.png", width=1, height=1, opacity=0)
        self.progress_row = ft.Row(
            width=CONTENT_WIDTH,
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            controls=[self.best_text, self.prefetch_image, self.progress_text],
        )

    def _build_question(self):
        self.flag_image = ft.Image(
            src="flags/br.png", width=FLAG_WIDTH, height=FLAG_HEIGHT, fit=ft.BoxFit.CONTAIN
        )
        self.frame_name = ink_text(
            "", FRAME_NAME_SIZE, text_align=ft.TextAlign.CENTER, max_lines=3,
            overflow=ft.TextOverflow.ELLIPSIS,
        )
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
        self.flag_box.animate_offset = self.flag_slide
        self.flag_box.animate_opacity = self.flag_slide
        self.question_text = ink_text(
            "", QUESTION_SIZE, text_align=ft.TextAlign.CENTER, max_lines=2,
            overflow=ft.TextOverflow.ELLIPSIS,
        )
        self.question_box = ft.Container(
            content=self.question_text, width=CONTENT_WIDTH, height=QUESTION_HEIGHT,
            alignment=ft.Alignment.CENTER, visible=False,
        )
        self.choice_buttons = [ChoiceButton(self._choice_handler(i)) for i in range(CHOICES_SHOWN)]
        self.choices_grid = ft.Column(
            width=CONTENT_WIDTH,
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
        self.review_button = styled_button(
            t("game.review"), on_click=lambda: self.on_review(), visible=False
        )
        self.no_mistakes_text = ink_text(
            t("game.no_mistakes"), BEST_SIZE, color=palette.correct, visible=False
        )

    def _choice_handler(self, index):
        async def on_click(e):
            await self.choose(index)
        return on_click

    def start(self, settings):
        """Start a new game with these settings. "Play again" reuses them."""
        self.settings = settings
        self.restart()

    def restart(self):
        settings = self.settings
        if settings.mode == PRACTICE:
            questions = [
                (mode, country) for mode in MODES for country in self.pools[mode]
                if country.code in self.mistakes.known(mode)
            ]
            if not questions:
                self.on_home()
                return
            self.game = new_mixed_game(questions, self.pools["flags"])
        elif settings.mode == DAILY:
            self.day = date.today()
            self.game = new_mixed_game(
                daily_questions(self.day, self.pools), self.pools["flags"],
                seed=self.day.isoformat(),
            )
        else:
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
        self.flag_box.opacity = 0
        self.choices_grid.opacity = 0
        self.page.run_task(self._enter_question)

    async def record(self):
        """Once per game, also when the player leaves in the middle. True if a new record."""
        if self.recorded or self.game is None:
            return False
        self.recorded = True
        mode = self.settings.mode
        if mode == DAILY:
            if self.game.results:  # leaving before answering doesn't use up the day
                await self.daily.submit(self.day, self.game.score, self.game.results)
            return False
        if mode == PRACTICE:
            return False
        return await self.store.submit(self.settings, self.game.score)

    # async: time.sleep() in a handler would freeze Flet's screen.
    async def choose(self, index):
        if self.showing_feedback:
            return
        self.showing_feedback = True
        game = self.game
        picked = game.choices[index]
        correct = answer(game, picked)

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
        animations = [asyncio.sleep(self.preferences.feedback_seconds)]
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

        if self.game is not game:  # the player left and started another game
            return
        if is_over(game):
            self.show_end(await self.record())
        else:
            await self._leave_question()
            next_country(game)
            self.show_question()
            self.update_status()
            await self._enter_question()
        # Flet skips its own redraw when a handler already called page.update().
        self.page.update()

    async def _leave_question(self):
        self.flag_box.animate_offset = self.flag_out
        self.flag_box.animate_opacity = self.flag_out
        self.flag_box.offset = ft.Offset(-FLAG_START_OFFSET, 0)
        self.flag_box.opacity = 0
        self.choices_grid.opacity = 0
        self.page.update()
        await asyncio.sleep(FLAG_OUT_MS / 1000)

    async def _enter_question(self):
        self.flag_box.animate_offset = self.flag_park
        self.flag_box.opacity = 0
        self.flag_box.offset = ft.Offset(FLAG_START_OFFSET, 0)
        self.page.update()
        await asyncio.sleep(0.05)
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
        self.showing_feedback = False
        game = self.game
        match = game.mode == "match"
        self.flag_box.content = self.frame_name if match else self.flag_image
        self.question_box.visible = game.mode == "capitals"
        self.flag_image.src = flag_src(game.current)
        self.frame_name.value = game.current.name
        if game.remaining and not match:
            self.prefetch_image.src = flag_src(game.remaining[-1])
        self.question_text.value = game.current.name
        for button, country in zip(self.choice_buttons, game.choices):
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
