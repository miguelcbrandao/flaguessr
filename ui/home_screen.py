import asyncio

import flet as ft

from game import MODES
from i18n import t
from ui.theme import (
    FADE_IN_MS, FONT_LOAD_WAIT_S, HINT_SIZE, HOME_GAP, LABEL_SIZE, TITLE_SIZE,
    palette,
)
from ui.widgets import ink_text, screen, styled_button


class HomeScreen:
    def __init__(self, navigate, on_practice, count_mistakes, daily_panel):
        self.navigate = navigate
        self.daily_panel = daily_panel
        self.tab = 0
        self.on_practice = on_practice
        self.count_mistakes = count_mistakes
        self.footer = ft.Container(padding=ft.Padding.only(bottom=24))
        self.content = ft.Container(
            opacity=0,
            expand=True,
            animate_opacity=ft.Animation(FADE_IN_MS, ft.AnimationCurve.EASE_IN),
            content=ft.Column(
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Container(
                        expand=True,
                        alignment=ft.Alignment.CENTER,
                        content=ft.Column(
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                            alignment=ft.MainAxisAlignment.CENTER,
                            spacing=HOME_GAP,
                            controls=[
                                ink_text("Flaguessr", TITLE_SIZE),
                                *[
                                    styled_button(
                                        t(f"mode.{mode}"), on_click=self._opener(mode)
                                    )
                                    for mode in MODES
                                ],
                            ],
                        ),
                    ),
                    self.footer,
                ],
            ),
        )
        self.refresh()

    def _opener(self, mode):
        return lambda: self.navigate(f"/{mode}")

    def refresh(self):
        """Show how many mistakes wait for practice (they change after every game)."""
        count = self.count_mistakes()
        if count:
            self.footer.content = ft.TextButton(
                content=ink_text(t("home.practice", count=count), LABEL_SIZE),
                icon=ft.Icons.REPLAY,
                icon_color=palette.text_primary,
                on_click=lambda: self.on_practice(),
            )
        else:
            self.footer.content = ink_text(t("home.no_mistakes"), HINT_SIZE, color=palette.text_muted)

    def view(self):
        self.refresh()
        appbar = ft.AppBar(
            bgcolor=ft.Colors.TRANSPARENT,
            elevation=0,
            automatically_imply_leading=False,
            actions=[
                ft.IconButton(
                    ft.Icons.BAR_CHART, icon_color=palette.text_primary, icon_size=30,
                    tooltip=t("home.progress"),
                    on_click=lambda: self.navigate("/progress"),
                ),
                ft.IconButton(
                    ft.Icons.SETTINGS, icon_color=palette.text_primary, icon_size=30,
                    tooltip=t("home.settings"),
                    on_click=lambda: self.navigate("/settings"),
                ),
            ],
        )
        tabs = ft.Tabs(
            length=2,
            selected_index=self.tab,
            expand=True,
            on_change=self._tab_changed,
            content=ft.Column(
                expand=True,
                spacing=0,
                controls=[
                    ft.TabBarView(expand=True,
                                  controls=[self.content, self.daily_panel.control()]),
                    ft.TabBar(
                        tabs=[ft.Tab(icon=ft.Icons.HOME), ft.Tab(icon=ft.Icons.CALENDAR_MONTH)],
                        scrollable=False,
                        label_color=palette.text_primary,
                        unselected_label_color=palette.text_muted,
                        indicator_color=palette.accent,
                        divider_color=palette.border,
                    ),
                ],
            ),
        )
        return screen("/", [tabs], appbar=appbar, padding=0)

    def _tab_changed(self, e):
        self.tab = e.control.selected_index

    def show(self):
        """Visible at once, without the fade-in (a home rebuilt in a new language)."""
        self.content.opacity = 1

    async def fade_in(self, page):
        await asyncio.sleep(FONT_LOAD_WAIT_S)
        self.content.opacity = 1
        page.update()
