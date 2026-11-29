"""A mode's setup screen: pick the level, lives or no lives, and how many flags."""

import flet as ft

from ui.settings import FLAG_COUNT_OPTIONS, LEVEL_LABELS, GameSettings
from ui.theme import (
    COUNT_BUTTON_WIDTH, FADED, GAP, HALF_BUTTON_WIDTH, HEART_RED, INK, NUMBER_FONT,
    RECORD_LABEL_SPACING, RECORD_LABEL_WIDTH, SETUP_GAP, SUBTITLE_SIZE, THIRD_BUTTON_WIDTH,
    TROPHY_SIZE,
)
from ui.widgets import ink_text, option_button, screen, styled_button


class SetupScreen:
    """One per mode. Its buttons are created once and kept, so the screen remembers
    the player's choices and can restyle them when one changes.

    on_start(settings) is called when a count button is tapped."""

    def __init__(self, mode, title, count_question, store, on_start, on_home):
        self.mode = mode
        self.title = title
        self.count_question = count_question
        self.store = store
        self.on_start = on_start
        self.on_home = on_home
        self.level = 1
        self.unlimited_lives = False

        self.level_buttons = {
            number: option_button(label, self._level_handler(number), THIRD_BUTTON_WIDTH)
            for number, label in LEVEL_LABELS.items()
        }
        self.lives_button = styled_button(
            "", on_click=self._lives_handler(False), width=HALF_BUTTON_WIDTH,
            icon=ft.Icons.FAVORITE,
        )
        self.lives_button.content.color = HEART_RED
        self.no_lives_button = styled_button(
            "", on_click=self._lives_handler(True), width=HALF_BUTTON_WIDTH,
            icon=ft.Icons.ALL_INCLUSIVE,
        )
        self.record_labels = {}  # flag count -> the "🏆 180" label beside its button
        self.count_rows = [self._count_row(count) for count in FLAG_COUNT_OPTIONS]
        self.pick_level(1)
        self.pick_lives(False)

    # Handlers are made by these small factories so each takes no arguments.
    # (A `lambda n=number: ...` would not work: Flet sees one parameter and passes
    # the click event into it.)
    def _level_handler(self, number):
        return lambda: self.pick_level(number)

    def _lives_handler(self, unlimited):
        return lambda: self.pick_lives(unlimited)

    def _start_handler(self, count):
        return lambda: self.on_start(self.settings(count))

    def settings(self, count):
        """The game the player gets by tapping `count` with the current choices."""
        return GameSettings(self.mode, self.level, count, self.unlimited_lives)

    def pick_level(self, number):
        self.level = number
        for each, button in self.level_buttons.items():
            button.opacity = 1 if each == number else FADED
        self.refresh_records()

    def pick_lives(self, unlimited):
        self.unlimited_lives = unlimited
        self.lives_button.opacity = FADED if unlimited else 1
        self.no_lives_button.opacity = 1 if unlimited else FADED
        self.refresh_records()

    def refresh_records(self):
        """Show, beside each count button, the record for the choices now selected."""
        for count, label in self.record_labels.items():
            best = self.store.best(self.settings(count))
            label.visible = bool(best)
            label.controls[1].value = str(best) if best else ""

    def _count_row(self, count):
        # The "25" button with its record in a label beside it ("🏆 180"). An empty
        # space of the same width on the other side keeps the button centered.
        button = styled_button(
            "All" if count is None else str(count),
            on_click=self._start_handler(count),
            width=COUNT_BUTTON_WIDTH,
        )
        label = ft.Row(
            spacing=4,
            visible=False,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Icon(ft.Icons.EMOJI_EVENTS, size=TROPHY_SIZE, color=INK),
                ink_text("", TROPHY_SIZE, font_family=NUMBER_FONT),
            ],
        )
        self.record_labels[count] = label
        return ft.Row(
            alignment=ft.MainAxisAlignment.CENTER,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=RECORD_LABEL_SPACING,
            controls=[
                ft.Container(width=RECORD_LABEL_WIDTH),  # balances the label on the right
                button,
                # The label keeps its width even when hidden, so buttons never shift.
                ft.Container(width=RECORD_LABEL_WIDTH, content=label),
            ],
        )

    def view(self):
        return screen(
            f"/{self.mode}",
            [
                ink_text("Level?", SUBTITLE_SIZE),
                ft.Row(
                    controls=list(self.level_buttons.values()),
                    spacing=GAP,
                    alignment=ft.MainAxisAlignment.CENTER,
                ),
                ink_text("Lives?", SUBTITLE_SIZE),
                ft.Row(
                    controls=[self.lives_button, self.no_lives_button],
                    spacing=GAP,
                    alignment=ft.MainAxisAlignment.CENTER,
                ),
                ink_text(self.count_question, SUBTITLE_SIZE),
                *self.count_rows,
            ],
            title=self.title,
            on_home=self.on_home,
            vertical_alignment=ft.MainAxisAlignment.CENTER,
            spacing=SETUP_GAP,
        )
