"""The home screen: title and one button per mode; Progress and Settings at the
top; a discreet "Practice mistakes" link at the bottom."""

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
    def __init__(self, navigate, on_practice, count_mistakes):
        self.navigate = navigate
        self.on_practice = on_practice
        self.count_mistakes = count_mistakes  # how many mistakes are waiting
        self.footer = ft.Container(padding=ft.Padding.only(bottom=24))
        # Created once, so the fade-in below happens when the app opens, not every
        # time the player returns home. It starts invisible: the custom font loads
        # after the first frame, so this hides the title switching fonts.
        self.content = ft.Container(
            opacity=0,
            expand=True,
            animate_opacity=ft.Animation(FADE_IN_MS, ft.AnimationCurve.EASE_IN),
            content=ft.Column(
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    # The title and modes take the free space, centered; the
                    # Practice link sits under them, at the bottom.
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
        # Zero-argument handler that knows its mode (see setup_screen.py).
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
        # A see-through top bar with two icons, top right: Progress and Settings.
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
        return screen("/", [self.content], appbar=appbar)

    def show(self):
        """Visible at once, without the fade-in (a home rebuilt in a new language)."""
        self.content.opacity = 1

    async def fade_in(self, page):
        # Give the font time to load while the home is invisible, then fade it in.
        await asyncio.sleep(FONT_LOAD_WAIT_S)
        self.content.opacity = 1
        page.update()
