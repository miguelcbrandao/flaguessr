from datetime import date

import flet as ft

from daily import MAX_SCORE, QUESTIONS, grid
from i18n import t
from ui.theme import (
    BEST_SIZE, HINT_SIZE, LABEL_SIZE, NUMBER_FONT, SCORE_SIZE, SETUP_GAP, SUBTITLE_SIZE,
    palette,
)
from ui.widgets import ink_text, styled_button

SQUARE_SIZE = 18
FLAME_SIZE = 40


class DailyPanel:
    def __init__(self, daily, on_play):
        self.daily = daily
        self.on_play = on_play
        self.share = ft.Share()
        self.clipboard = ft.Clipboard()
        self.copied = ink_text(t("daily.copied"), HINT_SIZE, visible=False)

    def control(self):
        """Built fresh every time the home is shown: the day may have changed."""
        today = date.today()
        daily = self.daily
        controls = [
            ink_text(t("daily.title"), SUBTITLE_SIZE),
            ink_text(today.strftime("%d/%m/%Y"), LABEL_SIZE),
            ft.Row(
                alignment=ft.MainAxisAlignment.CENTER,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Icon(ft.Icons.LOCAL_FIRE_DEPARTMENT, size=FLAME_SIZE,
                            color=palette.accent),
                    ink_text(str(daily.shown_streak(today)), SCORE_SIZE, font_family=NUMBER_FONT),
                ],
            ),
            ink_text(t("daily.streak"), LABEL_SIZE),
        ]
        if daily.best:
            controls.append(ink_text(t("game.best", best=daily.best), BEST_SIZE,
                                     font_family=NUMBER_FONT))
        if daily.played(today):
            controls += [
                ink_text(t("daily.today", score=daily.score, max=MAX_SCORE), LABEL_SIZE,
                         font_family=NUMBER_FONT),
                self._grid(daily.results),
                styled_button(t("daily.share"), on_click=self.share_result),
                self.copied,
                ft.TextButton(
                    content=ink_text(t("game.play_again"), HINT_SIZE),
                    on_click=lambda: self.on_play(),
                ),
            ]
        else:
            controls += [
                styled_button(t("daily.play"), on_click=lambda: self.on_play()),
            ]
        self.copied.visible = False
        return ft.Container(
            alignment=ft.Alignment.CENTER,
            content=ft.Column(
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                alignment=ft.MainAxisAlignment.CENTER,
                spacing=SETUP_GAP,
                controls=controls,
            ),
        )

    def _grid(self, results):
        colors = [palette.correct if right else palette.wrong for right in results]
        colors += [palette.border] * (QUESTIONS - len(results))
        return ft.Row(
            alignment=ft.MainAxisAlignment.CENTER,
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
