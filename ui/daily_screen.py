from datetime import date

import flet as ft

from daily import MAX_SCORE, QUESTIONS, grid, week
from i18n import t
from ui.theme import HINT_SIZE, is_modern, palette
from ui.widgets import ink_text, number_text, panel, raised_button, with_sfx

DAY_BOX = 28
SQUARE_SIZE = 14


class DailyCard:
    def __init__(self, daily, on_play):
        self.daily = daily
        self.on_play = on_play
        self.share = ft.Share()
        self.clipboard = ft.Clipboard()
        self.copied = ink_text(t("daily.copied"), HINT_SIZE, palette.on_primary, visible=False)

    def control(self):
        """Built fresh every time the home is shown: the day may have changed."""
        today = date.today()
        daily = self.daily
        light = palette.on_primary
        muted = ft.Colors.with_opacity(0.75, light)
        header = ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.START,
            controls=[
                ft.Column(spacing=2, controls=[
                    ink_text(t("daily.title"), 24, light, bold=is_modern()),
                    number_text(today.strftime("%d/%m/%Y"), 14, muted, bold=False),
                ]),
                ft.Row(spacing=2, vertical_alignment=ft.CrossAxisAlignment.CENTER, controls=[
                    ft.Icon(ft.Icons.LOCAL_FIRE_DEPARTMENT, size=30, color=palette.gold),
                    number_text(str(daily.shown_streak(today)), 26, light),
                ]),
            ],
        )
        controls = [header, self._week(today, muted)]
        if daily.played(today):
            controls += [
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        number_text(t("daily.today", score=daily.score, max=MAX_SCORE), 18, light),
                        ft.IconButton(ft.Icons.SHARE, icon_color=palette.gold,
                                      tooltip=t("daily.share"),
                                      on_click=with_sfx(self.share_result, "click")),
                    ],
                ),
                self._grid(daily.results),
                self.copied,
                ft.TextButton(content=ink_text(t("game.play_again"), 18, light),
                              on_click=with_sfx(lambda: self.on_play(), "bong")),
            ]
        else:
            controls.append(raised_button(
                t("daily.play"), lambda: self.on_play(), fill=palette.gold,
                color=palette.on_gold, height=48, size=22, bold=True, radius=12, shadow=False,
                shadow_color=palette.gold_shadow, sfx="bong",
            ))
        self.copied.visible = False
        return panel(ft.Column(spacing=14, controls=controls), fill=palette.elevated,
                     gradient=True)

    def _week(self, today, muted):
        played = self.daily.days
        boxes = []
        for letter, day in zip(t("daily.week"), week(today)):
            if day in played:
                fill, icon = palette.correct, ft.Icons.CHECK
            elif day == today:
                fill, icon = palette.gold, None
            else:
                fill = ft.Colors.with_opacity(0.18, palette.on_primary) if is_modern() else None
                icon = None
            boxes.append(ft.Column(
                expand=True, spacing=4, horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    number_text(letter, 12, muted, bold=False),
                    ft.Container(
                        width=DAY_BOX, height=DAY_BOX, border_radius=8, bgcolor=fill,
                        border=None if is_modern() else ft.Border.all(1.5, palette.primary),
                        alignment=ft.Alignment.CENTER,
                        content=ft.Icon(icon, size=16, color=palette.on_primary) if icon else None,
                    ),
                ],
            ))
        return ft.Row(boxes, spacing=4)

    def _grid(self, results):
        colors = [palette.correct if right else palette.wrong for right in results]
        colors += [palette.primary] * (QUESTIONS - len(results))
        return ft.Row(
            spacing=3,
            controls=[
                ft.Container(width=SQUARE_SIZE, height=SQUARE_SIZE, bgcolor=color,
                             border_radius=3)
                for color in colors
            ],
        )

    async def share_result(self):
        daily = self.daily
        text = t("daily.share_text", date=daily.last_day.strftime("%d/%m"),
                 score=daily.score, max=MAX_SCORE)
        text = f"{text}\n{grid(daily.results)}"
        try:
            await self.share.share_text(text)
        except Exception:
            await self.clipboard.set(text)
            self.copied.visible = True
