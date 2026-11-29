import flet as ft

from countries import REGION_NAMES
from game import MODES
from i18n import t
from progress import region_progress
from ui.settings import region_label
from ui.theme import CHIP_OPACITY, CONTENT_WIDTH, is_modern, palette
from ui.widgets import (
    drop_shadow, highlight_gradient, ink_text, number_text, paint_segment, panel, screen,
    segment, segmented,
)

RING_SIZE = 86
BAR_HEIGHT = 8


class ProgressScreen:
    def __init__(self, progress, pools):
        self.progress = progress
        self.pools = pools
        self.mode = "flags"
        self.mode_chips = {mode: segment(self._mode_handler(mode)) for mode in MODES}
        self.world = ft.Container()
        self.rows = ft.Column(spacing=10)

    def _mode_handler(self, mode):
        def on_click():
            self.mode = mode
            self.refresh()
        return on_click

    def refresh(self):
        for mode, control in self.mode_chips.items():
            color = paint_segment(control, mode == self.mode)
            label = t(f"mode.{mode}")
            control.expand = len(label)  # longer names get more room ("Caça Bandeiras")
            control.content = ink_text(label, 16, color, bold=is_modern(), max_lines=1,
                                       no_wrap=True)
        counts = region_progress(self.pools[self.mode], self.progress.known(self.mode))
        self.world.content = self._world(*counts[None])
        self.rows.controls = [self._row(r, *counts[r]) for r in REGION_NAMES]

    def _world(self, known, total):
        if is_modern():
            return self._modern_world(known, total)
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

    def _modern_world(self, known, total):
        share = known / total if total else 0
        ring = ft.Stack(
            width=RING_SIZE, height=RING_SIZE, alignment=ft.Alignment.CENTER,
            controls=[
                ft.ProgressRing(value=1, width=RING_SIZE, height=RING_SIZE, stroke_width=11,
                                color=palette.track),
                ft.ShaderMask(
                    shader=highlight_gradient(), blend_mode=ft.BlendMode.SRC_IN,
                    content=ft.ProgressRing(value=share, width=RING_SIZE, height=RING_SIZE,
                                            stroke_width=11, color="#FFFFFF",
                                            stroke_cap=ft.StrokeCap.ROUND),
                ),
                number_text(f"{round(share * 100)}%", 20),
            ],
        )
        return panel(
            ft.Row(spacing=18, vertical_alignment=ft.CrossAxisAlignment.CENTER, controls=[
                ring,
                ft.Column(spacing=0, controls=[
                    ink_text(region_label(None), 26, bold=True),
                    number_text(f"{known}/{total}", 15, palette.text_muted, bold=False),
                ]),
            ]),
        )

    def _row(self, region, known, total):
        share = known / total if total else 0
        modern = is_modern()
        return ft.Container(
            bgcolor=palette.surface if modern else ft.Colors.with_opacity(CHIP_OPACITY, palette.surface),
            border=None if modern else ft.Border.all(1.5, palette.border),
            shadow=drop_shadow(3) if modern else None,
            border_radius=16 if modern else 12,
            padding=ft.Padding.symmetric(horizontal=14, vertical=10),
            content=ft.Column(spacing=6, controls=[
                ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
                    ink_text(region_label(region), 19, bold=modern),
                    number_text(f"{known}/{total}  {round(share * 100)}%", 14, bold=False),
                ]),
                ft.ProgressBar(value=share, color=palette.region_colors[region],
                               bar_height=BAR_HEIGHT, bgcolor=palette.track,
                               border_radius=BAR_HEIGHT // 2),
            ]),
        )

    def view(self):
        self.refresh()
        modes = segmented(list(self.mode_chips.values()), 42)
        return screen(
            "/progress",
            [ft.Column(width=CONTENT_WIDTH, expand=True, spacing=14, scroll=ft.ScrollMode.AUTO,
                       controls=[modes, self.world, self.rows])],
            title=t("progress.title"),
        )
