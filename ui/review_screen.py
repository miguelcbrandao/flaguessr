import flet as ft

from game import ANSWER_FIELDS
from i18n import t
from ui.theme import CONTENT_WIDTH, CORNER_RADIUS, palette
from ui.widgets import flag_src, ink_text, screen

REVIEW_FLAG_WIDTH = 72
REVIEW_FLAG_HEIGHT = 48
REVIEW_TEXT_SIZE = 18
REVIEW_COUNTRY_SIZE = 15
REVIEW_ICON_SIZE = 18


class ReviewScreen:
    def __init__(self, on_home):
        self.on_home = on_home

    def _answer_line(self, text, icon, color, crossed=False):
        style = ft.TextStyle(decoration=ft.TextDecoration.LINE_THROUGH) if crossed else None
        return ft.Row(
            spacing=4,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Icon(icon, size=REVIEW_ICON_SIZE, color=color),
                ft.Text(
                    text, size=REVIEW_TEXT_SIZE, weight=ft.FontWeight.BOLD, color=color,
                    style=style, expand=True, max_lines=2, overflow=ft.TextOverflow.ELLIPSIS,
                ),
            ],
        )

    def _row(self, asked, picked, answer_field):
        lines = []
        if answer_field == "capital":
            lines.append(ink_text(asked.name, REVIEW_COUNTRY_SIZE))
        lines.append(
            self._answer_line(getattr(asked, answer_field), ft.Icons.CHECK, palette.correct)
        )
        lines.append(
            self._answer_line(
                getattr(picked, answer_field), ft.Icons.CLOSE, palette.wrong, crossed=True
            )
        )
        return ft.Container(
            bgcolor=ft.Colors.with_opacity(0.55, palette.surface),
            border=ft.Border.all(1, palette.border),
            border_radius=CORNER_RADIUS,
            padding=10,
            content=ft.Row(
                spacing=12,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Image(
                        src=flag_src(asked), width=REVIEW_FLAG_WIDTH,
                        height=REVIEW_FLAG_HEIGHT, fit=ft.BoxFit.CONTAIN,
                    ),
                    ft.Column(spacing=2, expand=True, controls=lines),
                ],
            ),
        )

    def view(self, route, game):
        """Built fresh each time from the game that just ended."""
        mistakes = ft.ListView(
            width=CONTENT_WIDTH,
            expand=True,
            spacing=10,
            padding=ft.Padding.symmetric(horizontal=0, vertical=12),
            controls=[
                self._row(asked, picked, ANSWER_FIELDS[mode])
                for asked, picked, mode in game.mistakes
            ],
        )
        return screen(route, [mistakes], title=t("review.title"), on_home=self.on_home)
