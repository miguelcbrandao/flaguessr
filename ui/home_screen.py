"""The home screen: title and one button per mode."""

import asyncio

import flet as ft

from ui.theme import FADE_IN_MS, FONT_LOAD_WAIT_S, HOME_GAP, TITLE_SIZE
from ui.widgets import ink_text, screen, styled_button


class HomeScreen:
    def __init__(self, navigate):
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
                    styled_button("Flags", on_click=lambda: navigate("/flags")),
                    styled_button("Capitals", on_click=lambda: navigate("/capitals")),
                ],
            ),
        )

    def view(self):
        return screen("/", [self.content], vertical_alignment=ft.MainAxisAlignment.CENTER)

    async def fade_in(self, page):
        # Give the font time to load while the home is invisible, then fade it in.
        await asyncio.sleep(FONT_LOAD_WAIT_S)
        self.content.opacity = 1
        page.update()
