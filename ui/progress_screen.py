"""The Progress screen ("/progress", from home): how many flags the player has
guessed right at least once, for the whole world and per continent.

Each mode has its own progress; one button per mode at the top switches
between them. progress.py does the counting; this class only shows it.
"""

import flet as ft

from countries import REGION_NAMES
from i18n import t
from progress import region_progress
from game import MODES
from ui.settings import region_label
from ui.theme import (
    CONTENT_WIDTH, CORNER_RADIUS, GAP, LABEL_SIZE, NUMBER_FONT, SETUP_GAP,
    THIRD_BUTTON_WIDTH, palette,
)
from ui.widgets import ink_text, option_button, screen

WORLD_SIZE = 26  # the World row's text, bigger than the continents'
BAR_HEIGHT = 8


class ProgressScreen:
    def __init__(self, progress, pools, on_home):
        self.progress = progress  # a CodeStore of the codes guessed right
        self.pools = pools  # mode -> the countries that mode can ask about
        self.on_home = on_home
        self.mode = "flags"
        self.mode_buttons = {
            mode: option_button(t(f"mode.{mode}"), self._mode_handler(mode), THIRD_BUTTON_WIDTH)
            for mode in MODES
        }
        self.rows = ft.Column(spacing=SETUP_GAP, width=CONTENT_WIDTH)

    def _mode_handler(self, mode):
        # Zero-argument handler that knows its mode (see setup_screen.py).
        def on_click():
            self.mode = mode
            self.refresh()
        return on_click

    def refresh(self):
        for mode, button in self.mode_buttons.items():
            button.opacity = 1 if mode == self.mode else palette.faded
        counts = region_progress(self.pools[self.mode], self.progress.known(self.mode))
        self.rows.controls = [
            self._row(region_label(region), *counts[region], big=region is None)
            for region in [None, *REGION_NAMES]
        ]

    def _row(self, name, known, total, big=False):
        # "Europe        15/53  28%" with a bar under it.
        size = WORLD_SIZE if big else LABEL_SIZE
        share = known / total if total else 0
        return ft.Container(
            bgcolor=ft.Colors.with_opacity(0.55, palette.surface),
            border=ft.Border.all(2 if big else 1, palette.border),
            border_radius=CORNER_RADIUS,
            padding=12,
            content=ft.Column(
                spacing=6,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ink_text(name, size),
                            ink_text(f"{known}/{total}  {round(share * 100)}%", size,
                                     font_family=NUMBER_FONT),
                        ],
                    ),
                    ft.ProgressBar(
                        value=share, color=palette.accent, bar_height=BAR_HEIGHT,
                        bgcolor=ft.Colors.with_opacity(0.3, palette.border),
                        border_radius=BAR_HEIGHT // 2,
                    ),
                ],
            ),
        )

    def view(self):
        self.refresh()  # progress may have grown since last time
        return screen(
            "/progress",
            [
                ft.Row(
                    controls=list(self.mode_buttons.values()),
                    spacing=GAP,
                    alignment=ft.MainAxisAlignment.CENTER,
                ),
                self.rows,
            ],
            title=t("progress.title"),
            on_home=self.on_home,
            vertical_alignment=ft.MainAxisAlignment.CENTER,
            spacing=SETUP_GAP * 2,
        )
