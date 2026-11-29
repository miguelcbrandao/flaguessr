import flet as ft

from countries import REGION_NAMES
from game import MODES
from i18n import t
from progress import region_progress
from ui.settings import region_label
from ui.theme import CHIP_OPACITY, CONTENT_WIDTH, palette
from ui.widgets import chip, chip_colors, ink_text, number_text, panel, screen

RING_SIZE = 86
BAR_HEIGHT = 8


class ProgressScreen:
    def __init__(self, progress, pools):
        self.progress = progress
        self.pools = pools
        self.mode = "flags"
        self.mode_chips = {mode: chip(self._mode_handler(mode), height=None, radius=0)
                           for mode in MODES}
        self.world = ft.Container()
        self.rows = ft.Column(spacing=10)

    def _mode_handler(self, mode):
        def on_click():
            self.mode = mode
            self.refresh()
        return on_click

    def refresh(self):
        for mode, control in self.mode_chips.items():
            fill, color = chip_colors(mode == self.mode)
            control.bgcolor = fill if mode == self.mode else None
            control.border = None
            control.content = ink_text(t(f"mode.{mode}"), 16, color)
        counts = region_progress(self.pools[self.mode], self.progress.known(self.mode))
        self.world.content = self._world(*counts[None])
        self.rows.controls = [self._row(region_label(r), *counts[r]) for r in REGION_NAMES]

    def _world(self, known, total):
        share = known / total if total else 0
        light = palette.on_primary
        ring = ft.Stack(
            width=RING_SIZE, height=RING_SIZE, alignment=ft.Alignment.CENTER,
            controls=[
                ft.ProgressRing(value=share, width=RING_SIZE, height=RING_SIZE,
                                stroke_width=11, color=palette.gold, bgcolor=palette.primary),
                number_text(f"{round(share * 100)}%", 20, light),
            ],
        )
        return panel(
            ft.Row(spacing=18, vertical_alignment=ft.CrossAxisAlignment.CENTER, controls=[
                ring,
                ft.Column(spacing=0, controls=[
                    ink_text(region_label(None), 26, light),
                    number_text(f"{known}/{total}", 15,
                                ft.Colors.with_opacity(0.8, light), bold=False),
                ]),
            ]),
            fill=palette.elevated, shadow_depth=0,
        )

    def _row(self, name, known, total):
        share = known / total if total else 0
        return ft.Container(
            bgcolor=ft.Colors.with_opacity(CHIP_OPACITY, palette.surface),
            border=ft.Border.all(1.5, palette.border),
            border_radius=12,
            padding=ft.Padding.symmetric(horizontal=14, vertical=10),
            content=ft.Column(spacing=6, controls=[
                ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
                    ink_text(name, 19),
                    number_text(f"{known}/{total}  {round(share * 100)}%", 14, bold=False),
                ]),
                ft.ProgressBar(value=share, color=palette.accent, bar_height=BAR_HEIGHT,
                               bgcolor=ft.Colors.with_opacity(0.2, palette.text_primary),
                               border_radius=BAR_HEIGHT // 2),
            ]),
        )

    def view(self):
        self.refresh()
        modes = ft.Container(
            height=42,
            border=ft.Border.all(2, palette.border),
            border_radius=999,
            clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
            content=ft.Row(list(self.mode_chips.values()), spacing=0),
        )
        return screen(
            "/progress",
            [ft.Column(width=CONTENT_WIDTH, expand=True, spacing=14, scroll=ft.ScrollMode.AUTO,
                       controls=[modes, self.world, self.rows])],
            title=t("progress.title"),
        )
