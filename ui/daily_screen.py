import asyncio
from datetime import date, datetime

import flet as ft

import daily as rules
import i18n
from i18n import t
from review import good_daily
from ui.sound import play
from ui.theme import font, is_modern, palette
from ui.widgets import drop_shadow, ink_text, number_text, panel, raised_button, screen, with_sfx

ROUTE = "/daily"
SIDE = 20
CLOSE_SIZE = 38
FIELD_HEIGHT = 52
ROW_HEIGHT = 46
BLOCK_HEIGHT = 34
HINT_COLUMNS = (20, 20, 20, 27)  # 1fr 1fr 1fr 1.35fr
HINT_GAP = 6
SOLVED_PAUSE_S = 1.0
FLAG_WIDTH, FLAG_HEIGHT = 150, 100
BAR_MAX = 60
BAR_MIN = 4
DIRECTION_ICONS = {
    "north": ft.Icons.NORTH, "north_east": ft.Icons.NORTH_EAST, "east": ft.Icons.EAST,
    "south_east": ft.Icons.SOUTH_EAST, "south": ft.Icons.SOUTH,
    "south_west": ft.Icons.SOUTH_WEST, "west": ft.Icons.WEST,
    "north_west": ft.Icons.NORTH_WEST,
}


def card_border(width=2):
    return ft.Border.all(width, palette.card_border) if palette.card_border else None


def countdown_text():
    seconds = int(rules.time_to_next(datetime.now()).total_seconds())
    return f"{seconds // 3600:02d}:{seconds % 3600 // 60:02d}:{seconds % 60:02d}"


def date_text(day: date) -> str:
    return day.strftime("%d/%m/%Y")


def flag_of(code: str) -> str:
    return f"flags/{code.lower()}.png"


class DailyScreen:
    """The daily challenge: its home card, the game and the end screen."""

    def __init__(self, page, countries, schedule, store, on_home, on_game_end, on_new_day):
        self.page = page
        self.countries = countries
        self.schedule = schedule
        self.store = store
        self.on_home = on_home
        self.on_game_end = on_game_end  # (good_moment) -> True if Play was asked
        self.on_new_day = on_new_day
        self.on_play = None
        self.today = None
        self.day = None
        self.answer = None
        self.guesses: list[str] = []
        self.busy = False
        self.card_countdown = None
        self.share_service = ft.Share()
        self.clipboard = ft.Clipboard()
        self._build_game()
        self._build_end()

    # --- State ---------------------------------------------------------------------

    def open(self):
        """Today's game, as saved: from the first try, the middle or the end."""
        self.today = date.today()
        self.day = rules.day_index(self.today)
        self.answer = rules.answer_of(self.day, self.schedule)
        self.guesses = self.store.guesses_for(self.day)
        self.busy = False
        self.field.value = ""
        self.field.disabled = self.finished()
        self.dropdown.visible = False
        self.clear_button.visible = False
        self.game_area.visible = not self.finished()
        self.end_area.visible = self.finished()
        if self.finished():
            self._show_end()
        else:
            self._show_game()

    def finished(self) -> bool:
        return rules.is_finished(self.guesses, self.answer)

    def _language(self):
        return i18n.language

    # --- Home card -------------------------------------------------------------------

    def home_card(self):
        """Built fresh every time the home is shown: the day may have changed."""
        today = date.today()
        day = rules.day_index(today)
        answer = rules.answer_of(day, self.schedule)
        guesses = self.store.guesses_for(day)
        light = palette.on_primary
        muted = ft.Colors.with_opacity(0.75, light)
        header = ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.START,
            controls=[
                ft.Column(spacing=2, controls=[
                    ink_text(t("daily.title"), 26, light, bold=is_modern()),
                    number_text(t("daily.number", n=day + 1, date=date_text(today)), 13, muted,
                                bold=False),
                ]),
                ft.Row(spacing=2, vertical_alignment=ft.CrossAxisAlignment.CENTER, controls=[
                    ft.Icon(ft.Icons.LOCAL_FIRE_DEPARTMENT, size=28, color=palette.gold,
                            semantics_label=t("daily.streak")),
                    number_text(str(rules.shown_streak(self.store.stats, day)), 24, light),
                ]),
            ],
        )
        controls = [header]
        self.card_countdown = None
        if not rules.is_finished(guesses, answer):
            controls += [
                ink_text(t("daily.intro"), 15, muted),
                raised_button(t("daily.play"), self._play, fill=palette.gold,
                              color=palette.on_gold, height=50, size=22, bold=True, radius=14,
                              shadow=False, shadow_color=palette.gold_shadow, sfx="bong"),
            ]
        else:
            tries = rules.solved_on(guesses, answer)
            self.card_countdown = number_text(t("daily.next", t=countdown_text()), 13, muted,
                                              bold=False)
            controls += [
                ft.Row(spacing=10, vertical_alignment=ft.CrossAxisAlignment.CENTER, controls=[
                    ft.Icon(ft.Icons.CHECK_CIRCLE if tries else ft.Icons.CANCEL, size=28,
                            color=palette.correct_light if tries else palette.wrong_light),
                    ink_text(t("daily.solved", n=tries) if tries else t("daily.missed"), 20,
                             light, expand=True),
                    ft.Container(
                        bgcolor=palette.gold, border_radius=999,
                        padding=ft.Padding.symmetric(horizontal=10, vertical=3),
                        content=number_text(t("daily.points", n=rules.points(tries)), 14,
                                            palette.on_gold),
                    ),
                ]),
                ft.Row(spacing=6, vertical_alignment=ft.CrossAxisAlignment.CENTER, controls=[
                    ft.Icon(ft.Icons.SCHEDULE, size=16, color=muted), self.card_countdown,
                ]),
                ft.Container(
                    height=46, border_radius=14, border=ft.Border.all(2, palette.gold),
                    alignment=ft.Alignment.CENTER, on_click=with_sfx(self._play),
                    content=ink_text(t("daily.see_result"), 20, palette.gold, bold=is_modern()),
                ),
            ]
        return panel(ft.Column(spacing=14, controls=controls), fill=palette.elevated,
                     gradient=True)

    def _play(self):
        self.on_play()

    # --- Game ------------------------------------------------------------------------

    def _close_button(self):
        return ft.Container(
            width=CLOSE_SIZE, height=CLOSE_SIZE, border_radius=12, bgcolor=palette.surface,
            border=card_border(), shadow=drop_shadow(3), alignment=ft.Alignment.CENTER,
            on_click=with_sfx(lambda: self.on_home()), tooltip=t("game.leave"),
            content=ft.Icon(ft.Icons.CLOSE, size=20, color=palette.icon),
        )

    def _build_game(self):
        self.try_text = ink_text("", 21, role="title", text_align=ft.TextAlign.CENTER)
        self.points_text = number_text("", 15, palette.on_primary)
        points_pill = ft.Container(
            bgcolor=palette.primary, border_radius=999, border=card_border(),
            padding=ft.Padding.only(left=7, right=11, top=3, bottom=3),
            tooltip=t("daily.points_now"),
            content=ft.Row(tight=True, spacing=4, vertical_alignment=ft.CrossAxisAlignment.CENTER,
                           controls=[ft.Icon(ft.Icons.STARS, size=17, color=palette.gold),
                                     self.points_text]),
        )
        top = ft.Row(
            spacing=10, vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[self._close_button(), ft.Container(self.try_text, expand=True),
                      points_pill],
        )
        family, _ = font("number", True)
        self.clear_button = ft.IconButton(
            ft.Icons.CLOSE, icon_size=20, icon_color=palette.text_muted, visible=False,
            tooltip=t("daily.clear"), on_click=self._clear,
        )
        self.field = ft.TextField(
            hint_text=t("daily.type"),
            prefix_icon=ft.Icon(ft.Icons.SEARCH, color=palette.text_muted),
            suffix=self.clear_button,
            text_size=18,
            text_style=ft.TextStyle(font_family=family, color=palette.text_primary),
            hint_style=ft.TextStyle(font_family=family, color=palette.text_muted),
            cursor_color=palette.primary,
            bgcolor=palette.surface,
            filled=True,
            border_radius=16,
            border_width=2,
            border_color=palette.card_border or palette.surface,
            focused_border_color=palette.primary,
            focused_border_width=2,
            content_padding=ft.Padding.symmetric(horizontal=8, vertical=12),
            autocorrect=False,
            enable_suggestions=False,
            on_change=self._typed,
        )
        field_box = ft.Container(height=FIELD_HEIGHT, border_radius=16, shadow=drop_shadow(3),
                                 content=self.field)
        header = ft.Container(
            padding=ft.Padding.only(left=14, right=14, top=16, bottom=6),
            content=ft.Row(spacing=HINT_GAP, controls=[
                ft.Container(ink_text(t(key), 11, palette.text_muted, role="small",
                                      text_align=ft.TextAlign.CENTER),
                             expand=weight, alignment=ft.Alignment.CENTER)
                for key, weight in zip(("daily.continent", "daily.border", "daily.language",
                                        "daily.distance"), HINT_COLUMNS)
            ]),
        )
        self.guess_list = ft.ListView(expand=True, spacing=10,
                                      padding=ft.Padding.only(bottom=24))
        self.suggestions = ft.Column(spacing=0)
        self.dropdown = ft.Container(
            left=0, right=0, top=6, visible=False, bgcolor=palette.surface, border_radius=16,
            border=card_border() or ft.Border.all(1, palette.border),
            shadow=ft.BoxShadow(blur_radius=16, offset=ft.Offset(0, 6),
                                color=ft.Colors.with_opacity(0.28, palette.shadow)),
            clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
            content=self.suggestions,
        )
        below = ft.Stack(expand=True, controls=[
            ft.Column([header, self.guess_list], spacing=0, left=0, right=0, top=0, bottom=0),
            self.dropdown,
        ])
        self.game_area = ft.Column(
            expand=True, spacing=0,
            controls=[ft.Container(top, padding=ft.Padding.only(top=10, bottom=14)),
                      field_box, below],
        )

    def _show_game(self):
        number = min(len(self.guesses) + 1, rules.MAX_TRIES)
        self.try_text.value = t("daily.try", n=number)
        self.points_text.value = t("daily.points", n=rules.points(number))
        answer = self.countries[self.answer]
        cards = [self._guess_card(i + 1, self.countries[code], answer)
                 for i, code in enumerate(self.guesses)]
        self.guess_list.controls = cards[::-1]  # the latest on top

    def _block(self, weight, content, fill, label=None):
        return ft.Container(
            expand=weight, height=BLOCK_HEIGHT, border_radius=10, bgcolor=fill,
            alignment=ft.Alignment.CENTER, content=content, tooltip=label,
        )

    def _yes_no(self, weight, key, yes, on_card):
        label = f"{t(key)}: {t('daily.yes') if yes else t('daily.no')}"
        if on_card:
            fill, ink = ft.Colors.with_opacity(0.22, palette.on_primary), palette.on_primary
        elif yes:
            fill, ink = palette.correct, palette.on_primary
        else:
            fill, ink = palette.track, palette.text_primary
        icon = ft.Icon(ft.Icons.CHECK if yes else ft.Icons.CLOSE, size=20, color=ink,
                       semantics_label=label)
        return self._block(weight, icon, fill, label)

    def _guess_card(self, number, guess, answer):
        h = rules.hints(guess, answer)
        solved = h.correct
        ink = palette.on_primary if solved else palette.text_primary
        if solved:
            distance = ink_text(t("daily.got_it"), 13, ink, bold=True, role="number")
            dist_fill = ft.Colors.with_opacity(0.22, palette.on_primary)
            dist_label = t("daily.got_it")
        else:
            direction = rules.DIRECTIONS[h.direction]
            dist_label = f"{t('daily.distance')}: " \
                         f"{rules.format_km(h.km, t('daily.thousands'))}, {t('daily.dir.' + direction)}"
            distance = ft.Row(
                tight=True, spacing=3, vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[number_text(rules.format_km(h.km, t("daily.thousands")), 13, ink,
                                      no_wrap=True),
                          ft.Icon(DIRECTION_ICONS[direction], size=17, color=ink,
                                  semantics_label=t("daily.dir." + direction))],
            )
            dist_fill = palette.track
        weights = HINT_COLUMNS
        blocks = [
            self._yes_no(weights[0], "daily.continent", h.same_continent, solved),
            self._yes_no(weights[1], "daily.border", h.borders, solved),
            self._yes_no(weights[2], "daily.language", h.shares_language, solved),
            self._block(weights[3], distance, dist_fill, dist_label),
        ]
        return ft.Container(
            bgcolor=palette.correct if solved else palette.surface,
            border=card_border(), border_radius=16, shadow=drop_shadow(3),
            padding=ft.Padding.only(left=12, right=12, top=9, bottom=10),
            content=ft.Column(spacing=8, controls=[
                ft.Row(
                    spacing=10, vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ink_text(guess.name(self._language()), 19, ink, role="title",
                                 max_lines=1, overflow=ft.TextOverflow.ELLIPSIS, expand=True),
                        number_text(f"#{number}", 12, ink, bold=False, opacity=0.7),
                    ],
                ),
                ft.Row(blocks, spacing=HINT_GAP),
            ]),
        )

    def _typed(self, e=None):
        query = self.field.value or ""
        self.clear_button.visible = bool(query)
        found = rules.search(query, self.countries.values(), self._language(), set(self.guesses))
        divider = ft.Colors.with_opacity(0.15, palette.text_primary)
        bold_family, bold_weight = font("title", True)
        family, weight = font("title")
        rows = []
        for i, country in enumerate(found):
            before, bold, after = rules.highlight(country.name(self._language()), query)
            rows.append(ft.Container(
                height=ROW_HEIGHT, padding=ft.Padding.symmetric(horizontal=14),
                alignment=ft.Alignment.CENTER_LEFT,
                border=ft.Border(top=ft.BorderSide(1, divider)) if i else None,
                on_click=self._guess_handler(country.code),
                content=ft.Text(
                    max_lines=1, overflow=ft.TextOverflow.ELLIPSIS, size=19,
                    color=palette.text_primary, font_family=family, weight=weight,
                    spans=[
                        ft.TextSpan(before),
                        ft.TextSpan(bold, style=ft.TextStyle(font_family=bold_family,
                                                             weight=ft.FontWeight.BOLD)),
                        ft.TextSpan(after),
                    ],
                ),
            ))
        self.suggestions.controls = rows
        self.dropdown.visible = bool(rows)

    def _clear(self, e=None):
        self.field.value = ""
        self._typed()

    def _guess_handler(self, code):
        async def on_click(e):
            await self.guess(code)
        return on_click

    async def guess(self, code):
        if self.busy or self.finished() or code in self.guesses:
            return
        self.busy = True
        self.guesses.append(code)
        self.field.value = ""
        self.clear_button.visible = False
        self.dropdown.visible = False
        done = self.finished()
        self.field.disabled = done
        self._show_game()
        self.page.update()
        tries = rules.solved_on(self.guesses, self.answer)
        play("confirmation" if tries else ("error" if done else "click"))
        await self.store.save_guesses(self.day, self.guesses)
        if done:
            await self._finish(tries)
        else:
            self.busy = False
        self.page.update()

    async def _finish(self, tries):
        await self.store.finish(self.day, tries)
        moment = good_daily(tries, rules.solves_total(self.store.stats), self.store.review_asked)
        await asyncio.sleep(SOLVED_PAUSE_S)
        self.game_area.visible = False
        self.end_area.visible = True
        self._show_end()
        self.page.update()
        play("win" if tries else "game_over")
        if await self.on_game_end(moment) and moment:
            await self.store.mark_review_asked()

    # --- End -------------------------------------------------------------------------

    def _build_end(self):
        self.end_title = number_text("", 13, palette.text_muted, bold=False)
        top = ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[self._close_button(), self.end_title, ft.Container(width=CLOSE_SIZE)],
        )
        self.end_kicker = ink_text("", 16, palette.text_muted)
        self.end_flag = ft.Image(src="flags/pe.png", width=FLAG_WIDTH, height=FLAG_HEIGHT,
                                 fit=ft.BoxFit.COVER)
        self.end_name = ink_text("", 36, role="title", text_align=ft.TextAlign.CENTER,
                                 bold=is_modern())
        self.end_icon = ft.Icon(ft.Icons.CHECK_CIRCLE, size=19, color=palette.on_primary)
        self.end_text = ink_text("", 17, palette.on_primary)
        self.end_pill = ft.Container(
            border_radius=999, padding=ft.Padding.symmetric(horizontal=14, vertical=5),
            margin=ft.Margin.only(top=6),
            content=ft.Row([self.end_icon, self.end_text], tight=True, spacing=6,
                           vertical_alignment=ft.CrossAxisAlignment.CENTER),
        )
        result = panel(ft.Column(
            spacing=6, horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                self.end_kicker,
                ft.Container(self.end_flag, border=card_border(), border_radius=6,
                             clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
                             margin=ft.Margin.symmetric(vertical=4)),
                self.end_name, self.end_pill,
            ],
        ), radius=20, shadow_depth=5)
        self.stat_numbers = [number_text("", 24) for _ in range(3)]
        stat_row = ft.Row(controls=[
            ft.Column(expand=True, spacing=0, horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                      controls=[number, ink_text(t(key), 12, palette.text_muted,
                                                 text_align=ft.TextAlign.CENTER)])
            for number, key in zip(self.stat_numbers,
                                   ("daily.streak", "daily.best_streak", "daily.played"))
        ])
        self.bars = ft.Row(spacing=4, height=BAR_MAX + 16,
                           vertical_alignment=ft.CrossAxisAlignment.END)
        labels = ft.Row(spacing=4, controls=[
            ft.Container(number_text(label, 10, palette.text_muted), expand=True,
                         alignment=ft.Alignment.CENTER)
            for label in [*map(str, range(1, rules.MAX_TRIES + 1)), "✕"]
        ])
        stats = panel(ft.Column(spacing=0, controls=[
            stat_row,
            ft.Container(ink_text(t("daily.by_try"), 13, palette.text_muted),
                         margin=ft.Margin.only(top=14, bottom=6)),
            self.bars,
            ft.Container(labels, margin=ft.Margin.only(top=4)),
        ]), padding=ft.Padding.symmetric(horizontal=16, vertical=14), radius=20, shadow_depth=5)
        share = raised_button(t("daily.share"), self.share, height=56, size=22)
        share.content = ft.Row(
            [ft.Icon(ft.Icons.SHARE, size=22, color=palette.on_primary),
             ink_text(t("daily.share"), 22, palette.on_primary, bold=is_modern())],
            spacing=10, alignment=ft.MainAxisAlignment.CENTER,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )
        self.end_countdown = number_text("", 13, palette.text_muted, bold=False)
        self.copied = ink_text(t("daily.copied"), 14, palette.text_muted, visible=False)
        bottom = ft.Column(
            spacing=12, horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            controls=[
                share,
                ft.Row([ft.Icon(ft.Icons.SCHEDULE, size=16, color=palette.text_muted),
                        self.end_countdown, self.copied],
                       spacing=6, alignment=ft.MainAxisAlignment.CENTER,
                       vertical_alignment=ft.CrossAxisAlignment.CENTER),
            ],
        )
        self.end_area = ft.Column(
            expand=True, visible=False, spacing=0,
            controls=[
                ft.Column(expand=True, spacing=16, scroll=ft.ScrollMode.AUTO, controls=[
                    ft.Container(top, padding=ft.Padding.only(top=10, bottom=2)),
                    result, stats,
                ]),
                ft.Container(bottom, padding=ft.Padding.only(top=12, bottom=24)),
            ],
        )

    def _show_end(self):
        tries = rules.solved_on(self.guesses, self.answer)
        answer = self.countries[self.answer]
        self.end_title.value = t("daily.challenge", n=self.day + 1, date=date_text(self.today))
        self.end_kicker.value = t("daily.answer") if tries else t("daily.answer_was")
        self.end_flag.src = flag_of(answer.code)
        self.end_name.value = answer.name(self._language())
        pts = t("daily.points", n=rules.points(tries))
        self.end_text.value = (f"{t('daily.solved', n=tries)} · {pts}" if tries
                               else f"{t('daily.not_solved')} · {pts}")
        self.end_icon.icon = ft.Icons.CHECK_CIRCLE if tries else ft.Icons.CANCEL
        self.end_pill.bgcolor = palette.correct if tries else palette.wrong
        stats = self.store.stats
        for number, value in zip(self.stat_numbers,
                                 (rules.shown_streak(stats, self.day), stats.best_streak,
                                  stats.played)):
            number.value = str(value)
        today_slot = (tries - 1) if tries else rules.FAILED
        top = max(stats.solves) or 1
        self.bars.controls = [
            ft.Column(
                expand=True, spacing=2, alignment=ft.MainAxisAlignment.END,
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                controls=[
                    ft.Container(number_text(str(count), 9, palette.text_muted),
                                 alignment=ft.Alignment.CENTER),
                    ft.Container(
                        height=max(BAR_MIN, round(BAR_MAX * count / top)),
                        border_radius=ft.BorderRadius.only(top_left=4, top_right=4,
                                                           bottom_left=2, bottom_right=2),
                        bgcolor=self._bar_color(i, today_slot),
                    ),
                ],
            )
            for i, count in enumerate(stats.solves)
        ]
        self.end_countdown.value = t("daily.next", t=countdown_text())
        self.copied.visible = False

    def _bar_color(self, slot, today_slot):
        if slot != today_slot:
            return ft.Colors.with_opacity(0.35, palette.primary)
        return palette.wrong if slot == rules.FAILED else palette.correct

    async def share(self):
        text = rules.share_text(self.day, self.guesses, self.answer, self.countries)
        try:
            await self.share_service.share_text(text)
        except Exception:  # no share sheet (desktop, web)
            await self.clipboard.set(text)
            self.copied.visible = True

    # --- Clock -----------------------------------------------------------------------

    async def tick(self, new_day: bool):
        """Every second: the countdowns; at midnight, the new day's country."""
        text = t("daily.next", t=countdown_text())
        if self.card_countdown is not None:
            self.card_countdown.value = text
        self.end_countdown.value = text
        route = self.page.route
        if new_day:
            if route == ROUTE and self.finished():
                self.open()
            await self.on_new_day()
        if route in ("/", ROUTE):
            self.page.update()

    def view(self):
        if self.day is None:
            self.open()
        return screen(ROUTE, [ft.SafeArea(
            expand=True,
            content=ft.Container(
                expand=True, padding=ft.Padding.symmetric(horizontal=SIDE),
                content=ft.Column([self.game_area, self.end_area], expand=True),
            ),
        )], padding=0)
