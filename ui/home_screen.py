"""The home screen: title and one button per mode; Progress and Settings at the top."""

import asyncio

import flet as ft

from i18n import t
from ui.settings import MODES
from ui.theme import FADE_IN_MS, FONT_LOAD_WAIT_S, HOME_GAP, INK, TITLE_SIZE
from ui.widgets import ink_text, screen, styled_button


class HomeScreen:
    def __init__(self, navigate):
        self.navigate = navigate
        # Created once, so the fade-in below happens when the app opens, not every
        # time the player returns home. It starts invisible: the custom font loads
        # after the first frame, so this hides the title switching fonts.
        self.content = ft.Container(
            opacity=0,
            animate_opacity=ft.Animation(FADE_IN_MS, ft.AnimationCurve.EASE_IN),
            content=ft.Column(
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=HOME_GAP,
                controls=[
                    ink_text("Flaguessr", TITLE_SIZE),
                    *[
                        styled_button(t(f"mode.{mode}"), on_click=self._opener(mode))
                        for mode in MODES
                    ],
                ],
            ),
        )

    def _opener(self, mode):
        # Zero-argument handler that knows its mode (see setup_screen.py).
        return lambda: self.navigate(f"/{mode}")

    def view(self):
        # A see-through top bar with two icons, top right: Progress and Settings.
        appbar = ft.AppBar(
            bgcolor=ft.Colors.TRANSPARENT,
            elevation=0,
            automatically_imply_leading=False,
            actions=[
                ft.IconButton(
                    ft.Icons.BAR_CHART, icon_color=INK, icon_size=30, tooltip=t("home.progress"),
                    on_click=lambda: self.navigate("/progress"),
                ),
                ft.IconButton(
                    ft.Icons.SETTINGS, icon_color=INK, icon_size=30, tooltip=t("home.settings"),
                    on_click=lambda: self.navigate("/settings"),
                ),
            ],
        )
        return screen(
            "/", [self.content], appbar=appbar, vertical_alignment=ft.MainAxisAlignment.CENTER
        )

    def show(self):
        """Visible at once, without the fade-in (a home rebuilt in a new language)."""
        self.content.opacity = 1

    async def fade_in(self, page):
        # Give the font time to load while the home is invisible, then fade it in.
        await asyncio.sleep(FONT_LOAD_WAIT_S)
        self.content.opacity = 1
        page.update()
