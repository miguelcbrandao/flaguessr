import asyncio

import flet as ft

from game import MODES
from i18n import t
from ui.sound import play
from ui.theme import (
    CONTENT_WIDTH, CORNER_RADIUS, FADE_IN_MS, FONT_LOAD_WAIT_S, HINT_SIZE, is_modern, palette,
)
from ui.widgets import (
    drop_shadow, ink_text, number_text, pressable, screen, section_title, top_icon_button,
    with_sfx,
)

MODE_FLAGS = {"flags": "flags/fr.png", "capitals": "flags/it.png", "match": "flags/mx.png"}


class HomeScreen:
    def __init__(self, navigate, on_practice, count_mistakes, daily_card, best_of_mode):
        self.navigate = navigate
        self.on_practice = on_practice
        self.count_mistakes = count_mistakes
        self.daily_card = daily_card
        self.best_of_mode = best_of_mode
        self.daily_slot = ft.Container()
        self.mode_cards = ft.Column(spacing=12)
        self.footer = ft.Container(alignment=ft.Alignment.CENTER,
                                   padding=ft.Padding.only(top=16, bottom=28))
        header = ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Row(spacing=10, vertical_alignment=ft.CrossAxisAlignment.CENTER, controls=[
                    ft.Container(
                        width=40, height=40, border_radius=12 if is_modern() else 10,
                        border=None if is_modern() else ft.Border.all(2, palette.border),
                        shadow=drop_shadow(3) if is_modern() else None,
                        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
                        content=ft.Image(src="icon.png", fit=ft.BoxFit.COVER),
                    ),
                    ink_text("Flaguessr", 36, bold=True),
                ]),
                ft.Row(spacing=0, controls=[
                    top_icon_button(ft.Icons.BAR_CHART, lambda: self.navigate("/progress"),
                                    t("home.progress")),
                    ft.Container(width=8 if is_modern() else 0),
                    top_icon_button(ft.Icons.SETTINGS, lambda: self.navigate("/settings"),
                                    t("home.settings")),
                ]),
            ],
        )
        self.content = ft.Container(
            opacity=0,
            expand=True,
            width=CONTENT_WIDTH,
            animate_opacity=ft.Animation(FADE_IN_MS, ft.AnimationCurve.EASE_IN),
            padding=ft.Padding.only(top=14),
            content=ft.Column(
                expand=True,
                spacing=0,
                controls=[
                    ft.Column(
                        expand=True,
                        spacing=0,
                        scroll=ft.ScrollMode.AUTO,
                        controls=[
                            header,
                            ft.Container(height=14),
                            self.daily_slot,
                            ft.Container(height=26),
                            section_title(t("home.modes")),
                            ft.Container(height=12),
                            self.mode_cards,
                        ],
                    ),
                    self.footer,
                ],
            ),
        )
        self.refresh()

    def _opener(self, mode):
        def on_click():
            play("click")
            self.navigate(f"/{mode}")
        return on_click

    def _mode_card(self, mode):
        if is_modern():
            return self._modern_mode_card(mode)
        best = self.best_of_mode(mode)
        lines = [ink_text(t(f"mode.{mode}"), 22)]
        if best:
            lines.append(ft.Row(spacing=4, vertical_alignment=ft.CrossAxisAlignment.CENTER, controls=[
                ft.Icon(ft.Icons.EMOJI_EVENTS, size=15, color=palette.text_muted),
                number_text(t("game.best", best=best), 13, palette.text_muted, bold=False),
            ]))
        return ft.Container(
            bgcolor=palette.surface,
            border=ft.Border.all(2, palette.border),
            border_radius=CORNER_RADIUS,
            padding=ft.Padding.symmetric(horizontal=14, vertical=10),
            shadow=drop_shadow(3),
            on_click=self._opener(mode),
            ink=True,
            content=ft.Row(spacing=14, vertical_alignment=ft.CrossAxisAlignment.CENTER, controls=[
                ft.Container(
                    width=52, height=38, border_radius=6,
                    border=ft.Border.all(2, palette.border),
                    clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
                    content=ft.Image(src=MODE_FLAGS[mode], fit=ft.BoxFit.COVER),
                ),
                ft.Column(lines, spacing=0, expand=True),
                ft.Icon(ft.Icons.CHEVRON_RIGHT, size=26, color=palette.text_primary),
            ]),
        )

    def _modern_mode_card(self, mode):
        color, soft = palette.mode_colors[mode]
        best = self.best_of_mode(mode)
        lines = [ink_text(t(f"mode.{mode}"), 22, bold=True)]
        if best:
            lines.append(ft.Row(spacing=4, vertical_alignment=ft.CrossAxisAlignment.CENTER, controls=[
                ft.Icon(ft.Icons.EMOJI_EVENTS, size=15, color=palette.gold),
                number_text(t("game.best", best=best), 13, palette.text_muted),
            ]))
        return pressable(ft.Container(
            bgcolor=palette.surface,
            border_radius=20,
            padding=ft.Padding.symmetric(horizontal=12, vertical=10),
            shadow=drop_shadow(4),
            on_click=self._opener(mode),
            content=ft.Row(spacing=14, vertical_alignment=ft.CrossAxisAlignment.CENTER, controls=[
                ft.Container(
                    width=64, height=50, border_radius=14, bgcolor=soft, padding=8,
                    content=ft.Container(
                        border_radius=4, clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
                        content=ft.Image(src=MODE_FLAGS[mode], fit=ft.BoxFit.COVER),
                    ),
                ),
                ft.Column(lines, spacing=0, expand=True),
                ft.Container(
                    width=36, height=36, border_radius=12, bgcolor=color,
                    alignment=ft.Alignment.CENTER,
                    content=ft.Icon(ft.Icons.CHEVRON_RIGHT, size=24, color=palette.on_primary),
                ),
            ]),
        ), 70)

    def _practice_pill(self, count):
        on_click = with_sfx(lambda: self.on_practice(), "bong")
        if is_modern():
            return pressable(ft.Container(
                bgcolor=palette.gold_soft,
                border_radius=999,
                padding=ft.Padding.symmetric(horizontal=20, vertical=12),
                shadow=drop_shadow(3, palette.gold_shadow),
                on_click=on_click,
                content=ft.Row(tight=True, spacing=8, controls=[
                    ft.Icon(ft.Icons.REPLAY, size=22, color=palette.text_primary),
                    ink_text(t("home.practice", count=count), 18, bold=True),
                ]),
            ), 48)
        return ft.Container(
            border=ft.Border.all(2, palette.text_muted),
            border_radius=999,
            padding=ft.Padding.symmetric(horizontal=18, vertical=10),
            on_click=on_click,
            ink=True,
            content=ft.Row(tight=True, spacing=8, controls=[
                ft.Icon(ft.Icons.REPLAY, size=22, color=palette.text_primary),
                ink_text(t("home.practice", count=count), 18),
            ]),
        )

    def refresh(self):
        """Mistakes, records and the daily challenge change after every game."""
        self.daily_slot.content = self.daily_card.control()
        self.mode_cards.controls = [self._mode_card(mode) for mode in MODES]
        count = self.count_mistakes()
        if count:
            self.footer.content = self._practice_pill(count)
        else:
            self.footer.content = ink_text(t("home.no_mistakes"), HINT_SIZE,
                                           color=palette.text_muted)

    def view(self):
        self.refresh()
        return screen("/", [self.content])

    def show(self):
        """Visible at once, without the fade-in (a home rebuilt in a new language)."""
        self.content.opacity = 1

    async def fade_in(self, page):
        await asyncio.sleep(FONT_LOAD_WAIT_S)
        self.content.opacity = 1
        page.update()
