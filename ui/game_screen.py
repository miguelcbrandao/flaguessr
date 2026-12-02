import asyncio
import math
import time
from datetime import date

import flet as ft

from countries import game_pool
from daily import daily_questions
from game import (
    MODES, answer, flags_shown, is_over, is_won, new_game, new_mixed_game, next_country,
    starting_lives,
)
import rush
from i18n import t
from review import beat_previous_record, good_daily
from ui.settings import DAILY, PRACTICE
from ui.sound import play
from ui.theme import (
    CHOICE_MIN_SIZE, CHOICE_TEXT_SIZE, CHOICES_FADE_MS, CONTENT_WIDTH, CORNER_RADIUS,
    FLAG_HEIGHT, FLAG_OUT_MS, FLAG_PARK_MS, FLAG_SLIDE_MS, FLAG_START_OFFSET, FLAG_WIDTH,
    FRAME_HEIGHT, FRAME_NAME_SIZE, FRAME_NAME_LINES, FRAME_PADDING, GAP, HEART_SIZE,
    HEART_SPACING, QUESTION_HEIGHT, QUESTION_SIZE, fit_size, heart_size, is_modern,
    palette,
)
from ui.widgets import (
    ChoiceButton, drop_shadow, flag_src, go_back, highlight_gradient, ink_text, number_text,
    outline_button, panel, raised_button, screen, top_icon_button,
)

CHOICES_SHOWN = 4
RUSH_TICK = 0.1  # seconds between clock redraws
RUSH_WARNING = 10  # seconds left when the clock turns red
RUSH_RIGHT_PAUSE, RUSH_WRONG_PAUSE = 0.5, 0.85  # feedback before the next flag
PENALTY_TAG_SECONDS = 0.8
TIMER_PILL_WIDTH = 116


def square_size(answers):
    """The end grid's squares shrink so a long game still fits."""
    if answers <= 30:
        return 20 if is_modern() else 18
    if answers <= 80:
        return 12
    return 7


class GameScreen:
    def __init__(self, page, pools, store, progress, mistakes, daily, preferences, on_home,
                 on_review, on_game_end):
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
        self.on_game_end = on_game_end  # (good_moment) -> asks for a review when allowed

        self.settings = None
        self.game = None
        self.recorded = False
        self.showing_feedback = False
        self.clock = None  # Time Rush only
        self.paused = False
        self.red_until = 0.0  # monotonic time the clock stays red after a mistake

        self._build_status()
        self._build_rush_status()
        self._build_question()
        self._build_end()
        self._build_rush_end()

    def _build_status(self):
        self.modern = is_modern()
        if self.modern:
            self.bar_fill = ft.Container(gradient=highlight_gradient(), border_radius=999)
            self.bar_rest = ft.Container()
            self.progress_bar = ft.Container(
                height=12, expand=True, bgcolor=palette.track, border_radius=999,
                clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
                content=ft.Row([self.bar_fill, self.bar_rest], spacing=0),
            )
        else:
            self.progress_bar = ft.ProgressBar(value=0, expand=True, bar_height=12,
                                               color=palette.accent, border_radius=999,
                                               bgcolor=palette.track)
        self.hearts = ft.Row(spacing=HEART_SPACING)
        self.prefetch_image = ft.Image(src="flags/br.png", width=1, height=1, opacity=0)
        top = ft.Row(
            spacing=10,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                top_icon_button(ft.Icons.CLOSE, lambda: self.on_home()),
                self.progress_bar,
                self.hearts,
            ],
        )
        self.progress_text = number_text("", 15, palette.text_muted)
        self.score_number = number_text("0", 20, palette.on_gold if self.modern else palette.on_primary)
        if self.modern:
            score = ft.Container(
                bgcolor=palette.gold, border_radius=999, shadow=drop_shadow(3, palette.gold_shadow),
                padding=ft.Padding.symmetric(horizontal=14, vertical=4),
                content=ft.Row(tight=True, spacing=6, vertical_alignment=ft.CrossAxisAlignment.CENTER,
                               controls=[ft.Icon(ft.Icons.STAR_ROUNDED, size=20, color=palette.on_gold),
                                         self.score_number]),
            )
        else:
            score = ft.Row(spacing=8, vertical_alignment=ft.CrossAxisAlignment.CENTER, controls=[
                ink_text(t("game.score"), 17),
                ft.Container(
                    content=self.score_number,
                    bgcolor=palette.primary,
                    border=ft.Border.all(2, palette.border),
                    border_radius=999,
                    padding=ft.Padding.symmetric(horizontal=12, vertical=2),
                ),
            ])
        second = ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                self.progress_text,
                self.prefetch_image,
                score,
            ],
        )
        self.status = ft.Column([top, second], spacing=4)

    def _build_question(self):
        self.flag_image = ft.Image(
            src="flags/br.png", width=FLAG_WIDTH, height=FLAG_HEIGHT, fit=ft.BoxFit.CONTAIN
        )
        self.frame_name = ink_text(
            "", FRAME_NAME_SIZE, text_align=ft.TextAlign.CENTER, max_lines=FRAME_NAME_LINES,
            overflow=ft.TextOverflow.ELLIPSIS,
        )
        self.flag_box = ft.Container(
            content=self.flag_image,
            width=CONTENT_WIDTH,
            height=FRAME_HEIGHT,
            padding=FRAME_PADDING,
            alignment=ft.Alignment.CENTER,
            bgcolor=palette.surface,
            border=None if is_modern() else ft.Border.all(3, palette.border),
            border_radius=22 if is_modern() else CORNER_RADIUS,
            shadow=drop_shadow(6 if is_modern() else 5),
        )
        self.flag_slide = ft.Animation(FLAG_SLIDE_MS, ft.AnimationCurve.EASE_OUT)
        self.flag_out = ft.Animation(FLAG_OUT_MS, ft.AnimationCurve.EASE_IN)
        self.flag_park = ft.Animation(FLAG_PARK_MS)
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
        self.choice_buttons = [
            ChoiceButton(i, self._choice_handler(i)) for i in range(CHOICES_SHOWN)
        ]
        self.choices = ft.Container(
            margin=ft.Margin.only(top=16),
            animate_opacity=ft.Animation(CHOICES_FADE_MS, ft.AnimationCurve.EASE_IN),
        )
        self.play_area = ft.Column(
            spacing=GAP,
            controls=[self.status, self.rush_status, self.flag_box, self.question_box,
                      self.choices],
        )

    def _build_end(self):
        self.end_face = ft.Icon(ft.Icons.SENTIMENT_VERY_SATISFIED, size=96)
        if self.modern:
            self.end_face = ft.Container(
                width=112, height=112, border_radius=999, gradient=highlight_gradient(),
                shadow=drop_shadow(6, palette.primary_shadow), alignment=ft.Alignment.CENTER,
                content=ft.Icon(ft.Icons.EMOJI_EVENTS, size=58, color=palette.gold),
            )
        self.congrats_text = ink_text(t("game.congrats"), 26, bold=self.modern)
        self.result_text = ink_text("", 44, text_align=ft.TextAlign.CENTER, bold=self.modern)
        self.final_score = number_text("", 40)
        self.end_grid = ft.Row(wrap=True, spacing=4, run_spacing=4,
                               alignment=ft.MainAxisAlignment.CENTER)
        self.record_icon = ft.Icon(ft.Icons.EMOJI_EVENTS, size=20)
        self.record_text = ink_text("", 20)
        self.record_line = ft.Row(
            [self.record_icon, self.record_text], tight=True, spacing=4,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )
        if self.modern:
            self.record_line = ft.Container(
                border_radius=999, padding=ft.Padding.symmetric(horizontal=14, vertical=6),
                content=self.record_line,
            )
        summary = panel(ft.Column(
            spacing=12, horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Row([ink_text(t("game.score") + ":", 20), self.final_score], tight=True,
                       spacing=8, vertical_alignment=ft.CrossAxisAlignment.CENTER),
                self.end_grid,
                self.record_line,
            ],
        ))
        summary.width = CONTENT_WIDTH
        self.review_button = outline_button(t("game.review"), lambda: self.on_review(),
                                            icon=ft.Icons.REPLAY)
        self.no_mistakes_text = ink_text(t("game.no_mistakes"), 20, palette.correct,
                                         text_align=ft.TextAlign.CENTER)
        end_top = ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            controls=[top_icon_button(ft.Icons.ARROW_BACK, go_back, sfx=None),
                      top_icon_button(ft.Icons.HOME_ROUNDED, lambda: self.on_home())],
        )
        self.end_area = ft.Column(
            expand=True,
            visible=False,
            controls=[
                end_top,
                ft.Column(
                    expand=True,
                    spacing=8,
                    alignment=ft.MainAxisAlignment.CENTER,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[self.end_face, self.congrats_text, self.result_text,
                              ft.Container(height=6), summary],
                ),
                ft.Column(
                    spacing=12,
                    horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                    controls=[raised_button(t("game.play_again"), self.restart, sfx="bong"),
                              self.review_button, self.no_mistakes_text,
                              ft.Container(height=16)],
                ),
            ],
        )

    def _choice_handler(self, index):
        async def on_click(e):
            await self.choose(index)
        return on_click

    def start(self, settings):
        """"Play again" reuses the settings."""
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
        elif settings.rush:
            pool = game_pool(self.pools[settings.mode], settings.tiers, settings.region)
            self.game = rush.new_rush(pool, settings.mode)
        else:
            self.game = new_game(
                game_pool(self.pools[settings.mode], settings.tiers, settings.region),
                unlimited_lives=settings.unlimited_lives,
                flag_count=settings.flag_count,
                mode=settings.mode,
            )
        self.recorded = False
        self.clock = rush.Clock(settings.rush) if settings.rush else None
        self.paused = False
        self.red_until = 0.0
        self._next(self.game)
        self.status.visible = self.clock is None
        self.rush_status.visible = self.clock is not None
        self.play_area.visible = True
        self.end_area.visible = False
        self.rush_end_area.visible = False
        self.show_question()
        self.update_status()
        self.flag_box.opacity = 0
        self.choices.opacity = 0
        self.page.run_task(self._enter_question)
        if self.clock is not None:
            self.page.run_task(self._run_clock, self.game)

    def _next(self, game):
        if self.clock is not None:
            rush.next_rush_country(game)
        else:
            next_country(game)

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
        if self.clock is not None:
            return await self.store.submit(self.settings, rush.score(self.game))
        return await self.store.submit(self.settings, self.game.score)

    # async: time.sleep() in a handler would freeze Flet's screen.
    async def choose(self, index):
        if self.showing_feedback:
            return
        self.showing_feedback = True
        game = self.game
        picked = game.choices[index]
        correct = answer(game, picked)

        colorblind = self.preferences.colorblind or self.modern or self.clock is not None
        for button, country in zip(self.choice_buttons, game.choices):
            if country == game.current:
                button.paint(palette.correct, ft.Icons.CHECK if colorblind else None)
            elif country == picked:
                button.paint(palette.wrong, ft.Icons.CLOSE if colorblind else None)
            else:
                button.paint(faded=True)
            if game.mode == "flags":
                button.reveal(flag=flag_src(country))
            else:
                button.reveal(text=country.name)
        if self.clock is not None and not correct:
            rush.penalize(self.clock)
            self.red_until = time.monotonic() + PENALTY_TAG_SECONDS
            self.penalty_tag.visible = True
            self._paint_clock()
        self.update_status()
        self.page.update()
        play("confirmation" if correct else "error")
        if self.clock is not None:
            pause = RUSH_RIGHT_PAUSE if correct else RUSH_WRONG_PAUSE
        else:
            pause = self.preferences.feedback_seconds
        waits = [asyncio.sleep(pause)]
        mode, code = game.mode, game.current.code
        if correct:
            waits += [self.progress.add(mode, code), self.mistakes.remove(mode, code)]
        else:
            waits.append(self.mistakes.add(mode, code))
        await asyncio.gather(*waits)

        if self.game is not game:  # the player left and started another game
            return
        if self.clock is not None:
            if rush.is_up(self.clock):
                return  # the clock task ends the game
            await self._leave_question()
            if self.game is not game or rush.is_up(self.clock):
                return
            rush.next_rush_country(game)
            self.show_question()
            await self._enter_question()
        elif is_over(game):
            previous_best = self.store.best(self.settings)
            first_daily_try = self.settings.mode == DAILY and not self.daily.played(self.day)
            new_record = await self.record()
            self.show_end(new_record)
            self.page.update()
            await self.on_game_end(self._good_moment(previous_best, first_daily_try))
        else:
            await self._leave_question()
            next_country(game)
            self.show_question()
            self.update_status()
            await self._enter_question()
        # Flet skips its own redraw when a handler already called page.update().
        self.page.update()

    def _good_moment(self, previous_best, first_daily_try):
        """The end of a game worth a review request (rules in review.py)."""
        game, mode = self.game, self.settings.mode
        if mode == DAILY:
            return first_daily_try and good_daily(game.results, self.daily.streak)
        if mode == PRACTICE:
            return self.mistakes.count() == 0
        if self.clock is not None:
            return beat_previous_record(True, previous_best, rush.score(game))
        return beat_previous_record(is_won(game), previous_best, game.score)

    async def _leave_question(self):
        self.flag_box.animate_offset = self.flag_out
        self.flag_box.animate_opacity = self.flag_out
        self.flag_box.offset = ft.Offset(-FLAG_START_OFFSET, 0)
        self.flag_box.opacity = 0
        self.choices.opacity = 0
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
        self.choices.opacity = 1
        self.page.update()

    def update_status(self):
        game = self.game
        if self.clock is not None:
            self.rush_correct.value = str(rush.score(game))
            return
        self.score_number.value = str(game.score)
        if game.lives is None:
            self.hearts.controls = [
                ft.Icon(ft.Icons.ALL_INCLUSIVE, color=palette.text_primary, size=HEART_SIZE + 6)
            ]
        else:
            full = starting_lives(self.settings.flag_count)
            size = heart_size(full)
            self.hearts.controls = [
                ft.Icon(ft.Icons.FAVORITE, color=palette.heart, size=size,
                        opacity=1 if i < game.lives else 0.2)
                for i in range(full)
            ]
        shown = flags_shown(game)
        if self.modern:
            self.bar_fill.expand = shown
            self.bar_rest.expand = game.total - shown
            self.bar_fill.visible = shown > 0
        else:
            self.progress_bar.value = shown / game.total if game.total else 0
        text = f"{shown}/{game.total}"
        best = self.store.best(self.settings)
        if best:
            text += " · " + t("game.best", best=best)
        self.progress_text.value = text

    def show_question(self):
        self.showing_feedback = False
        game = self.game
        match = game.mode == "match"
        self.flag_box.content = self.frame_name if match else self.flag_image
        self.question_box.visible = game.mode == "capitals"
        self.flag_image.src = flag_src(game.current)
        self.frame_name.value = game.current.name
        self.frame_name.size = fit_size(game.current.name, FLAG_WIDTH, FRAME_NAME_LINES,
                                        FRAME_NAME_SIZE, CHOICE_TEXT_SIZE)
        if game.remaining and not match:  # next_country() takes from the end
            self.prefetch_image.src = flag_src(game.remaining[-1])
        self.question_text.value = game.current.name
        self.question_text.size = fit_size(game.current.name, CONTENT_WIDTH, 2, QUESTION_SIZE,
                                           CHOICE_MIN_SIZE)
        grid = self.preferences.layout == "grid"
        buttons = self.choice_buttons[:len(game.choices)]
        for button, country in zip(buttons, game.choices):
            if match:
                button.show(grid, flag=flag_src(country))
            else:
                button.show(grid, text=getattr(country, game.answer_field),
                            hint_flag=game.mode == "flags")
        if grid:
            self.choices.content = ft.Column(spacing=GAP, controls=[
                ft.Row(buttons[i:i + 2], spacing=GAP) for i in range(0, len(buttons), 2)
            ])
        else:
            self.choices.content = ft.Column(buttons, spacing=GAP)

    def show_end(self, new_record):
        game = self.game
        self.play_area.visible = False
        self.end_area.visible = True
        had_mistakes = bool(game.mistakes)
        self.review_button.visible = had_mistakes
        self.no_mistakes_text.visible = not had_mistakes
        won = is_won(game)
        play("win" if won else "game_over")
        if not self.modern:
            self.end_face.icon = (
                ft.Icons.SENTIMENT_VERY_SATISFIED if won else ft.Icons.SENTIMENT_DISSATISFIED
            )
            self.end_face.color = palette.correct if won else palette.wrong
        self.congrats_text.visible = won
        self.result_text.value = t("game.won") if won else t("game.over")
        self.final_score.value = str(game.score)
        size = square_size(len(game.results))
        self.end_grid.spacing = self.end_grid.run_spacing = max(2, size // 4)
        self.end_grid.controls = [
            ft.Container(width=size, height=size,
                         border_radius=6 if self.modern and size == 20 else max(2, size // 4),
                         bgcolor=palette.correct if right else palette.wrong)
            for right in game.results
        ]
        best = self.store.best(self.settings)
        self.record_line.visible = bool(new_record or best)
        if new_record:
            self.record_text.value = t("game.new_record")
            self.record_text.color = self.record_icon.color = palette.record
        elif best:
            self.record_text.value = t("game.best", best=best)
            self.record_text.color = self.record_icon.color = palette.text_primary
        if self.modern:
            self.record_line.bgcolor = palette.record_soft if new_record else None

    # --- Time Rush ---------------------------------------------------------------------

    def _build_rush_status(self):
        self.close_button = ft.Container(
            width=38, height=38, border_radius=12, bgcolor=palette.surface,
            border=ft.Border.all(2, palette.card_border) if palette.card_border else None,
            shadow=drop_shadow(3), alignment=ft.Alignment.CENTER, on_click=self._ask_leave,
            content=ft.Icon(ft.Icons.CLOSE, size=20, color=palette.icon),
        )
        self.timer_icon = ft.Icon(ft.Icons.TIMER, size=20)
        self.timer_text = number_text("", 22)
        self.timer_pill = ft.Container(
            width=TIMER_PILL_WIDTH, height=40, border_radius=999, bgcolor=palette.surface,
            shadow=drop_shadow(3), alignment=ft.Alignment.CENTER,
            content=ft.Row([self.timer_icon, self.timer_text], tight=True, spacing=6,
                           vertical_alignment=ft.CrossAxisAlignment.CENTER),
        )
        self.penalty_tag = ft.Container(
            bgcolor=palette.wrong, border_radius=999, visible=False,
            padding=ft.Padding.symmetric(horizontal=8, vertical=2),
            content=number_text(f"\u2212{rush.PENALTY}s", 14, palette.on_primary),
        )
        self.rush_correct = number_text("0", 22)
        self.time_fill = ft.Container(border_radius=999, expand=1)
        self.time_rest = ft.Container(expand=0)
        self.time_bar = ft.Container(
            height=10, bgcolor=palette.track, border_radius=999,
            clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
            content=ft.Row([self.time_fill, self.time_rest], spacing=0),
        )
        top = ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                self.close_button,
                ft.Row([self.timer_pill, self.penalty_tag], tight=True, spacing=6,
                       vertical_alignment=ft.CrossAxisAlignment.CENTER),
                ft.Row([ft.Icon(ft.Icons.STAR_ROUNDED, size=24, color=palette.gold),
                        self.rush_correct], tight=True, spacing=4,
                       vertical_alignment=ft.CrossAxisAlignment.CENTER),
            ],
        )
        self.rush_status = ft.Column([top, self.time_bar], spacing=10, visible=False)

    def _paint_clock(self):
        clock = self.clock
        seconds = math.ceil(clock.left)
        self.timer_text.value = f"{seconds // 60}:{seconds % 60:02d}"
        now = time.monotonic()
        red = clock.left <= RUSH_WARNING or now < self.red_until
        color = palette.wrong if red else palette.text_primary
        self.timer_icon.color = self.timer_text.color = color
        self.timer_pill.border = ft.Border.all(2, palette.wrong if red else palette.border)
        self.time_fill.bgcolor = palette.wrong if red else palette.accent
        self.time_fill.expand = max(0, round(clock.left * 10))
        self.time_rest.expand = max(0, round((clock.duration - clock.left) * 10))
        self.time_fill.visible = clock.left > 0
        if now >= self.red_until:
            self.penalty_tag.visible = False

    async def _run_clock(self, game):
        self._paint_clock()
        last = time.monotonic()
        while self.game is game and not self.recorded and not rush.is_up(self.clock):
            await asyncio.sleep(RUSH_TICK)
            now = time.monotonic()
            if not self.paused:
                rush.tick(self.clock, now - last)
            last = now
            if self.game is not game:
                return
            self._paint_clock()
            try:
                self.page.update()
            except RuntimeError:  # the screen is gone
                return
        if self.game is game and not self.recorded:
            await self._finish_rush()

    async def _finish_rush(self):
        previous_best = self.store.best(self.settings)
        new_record = await self.record()
        self.show_rush_end(new_record)
        self.page.update()
        await self.on_game_end(self._good_moment(previous_best, False))

    def app_hidden(self):
        """The clock stops while the app is in the background; back in, the player picks."""
        if self.clock is not None and not self.recorded and not self.paused:
            self._ask_leave()
            self.page.update()

    def _ask_leave(self, e=None):
        self.paused = True

        def stay(e=None):
            self.paused = False
            self.page.pop_dialog()

        def leave(e=None):
            self.page.pop_dialog()
            self.on_home()

        self.page.show_dialog(ft.AlertDialog(
            modal=True,
            title=ft.Text(t("game.leave_title")),
            actions=[ft.TextButton(t("game.stay"), on_click=stay),
                     ft.TextButton(t("game.leave"), on_click=leave)],
        ))

    def _build_rush_end(self):
        self.rush_count = number_text("", 52)
        self.rush_summary = ink_text("", 15, palette.text_muted, role="small",
                                     text_align=ft.TextAlign.CENTER)
        self.rush_grid = ft.Row(wrap=True, spacing=4, run_spacing=4, width=10 * 20 + 9 * 4,
                                alignment=ft.MainAxisAlignment.START)
        self.rush_record = ft.Container(
            border_radius=999, padding=ft.Padding.symmetric(horizontal=14, vertical=6),
            bgcolor=palette.record_soft,
            content=ft.Row([ft.Icon(ft.Icons.EMOJI_EVENTS, size=20, color=palette.record),
                            ink_text(t("game.new_record"), 18, palette.record)],
                           tight=True, spacing=4,
                           vertical_alignment=ft.CrossAxisAlignment.CENTER),
        )
        card = panel(ft.Column(
            spacing=12, horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Row([self.rush_count, ink_text(t("game.score"), 20)], tight=True,
                       spacing=8, vertical_alignment=ft.CrossAxisAlignment.END),
                self.rush_summary,
                self.rush_grid,
                self.rush_record,
            ],
        ))
        card.width = CONTENT_WIDTH
        self.rush_review = outline_button("", lambda: self.on_review(), icon=ft.Icons.REPLAY)
        top = ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            controls=[top_icon_button(ft.Icons.ARROW_BACK, go_back, sfx=None),
                      top_icon_button(ft.Icons.HOME_ROUNDED, lambda: self.on_home())],
        )
        self.rush_end_area = ft.Column(
            expand=True, visible=False,
            controls=[
                top,
                ft.Column(
                    expand=True, spacing=8, alignment=ft.MainAxisAlignment.CENTER,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[ft.Icon(ft.Icons.TIMER_OFF, size=96, color=palette.primary),
                              ink_text(t("game.times_up"), 40, bold=self.modern,
                                       text_align=ft.TextAlign.CENTER),
                              ft.Container(height=6), card],
                ),
                ft.Column(
                    spacing=12, horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                    controls=[raised_button(t("game.play_again"), self.restart, sfx="bong"),
                              self.rush_review, ft.Container(height=16)],
                ),
            ],
        )

    def show_rush_end(self, new_record):
        game = self.game
        self.play_area.visible = False
        self.end_area.visible = False
        self.rush_end_area.visible = True
        play("win" if new_record else "game_over")
        errors = rush.mistakes(game)
        self.rush_count.value = str(rush.score(game))
        self.rush_summary.value = t("game.rush_summary", c=rush.correct(game), e=errors,
                                    d=self.clock.duration)
        self.rush_grid.controls = [
            ft.Container(width=20, height=20, border_radius=6,
                         bgcolor=palette.correct if right else palette.wrong)
            for right in rush.shown_results(game)
        ]
        self.rush_record.visible = bool(new_record)
        self.rush_review.visible = errors > 0
        label = self.rush_review.content.controls[-1]
        label.value = t("game.review_count", n=errors)

    def view(self, route):
        return screen(
            route,
            [ft.SafeArea(
                expand=True,
                content=ft.Container(
                    width=CONTENT_WIDTH,
                    padding=ft.Padding.only(top=8),
                    content=ft.Column([self.play_area, self.end_area, self.rush_end_area],
                                      expand=True),
                ),
            )],
        )
