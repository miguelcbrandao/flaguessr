"""A mode's setup, in two pages:

1. "/<mode>":         which countries - a continent, or a level for all of them.
2. "/<mode>/options": how to play - lives or no lives, and how many flags.

Page 1 moves on by itself: tapping a level, or choosing a continent (which ignores
the level). Page 2 starts the game when a count is tapped.
"""

import flet as ft

from countries import REGION_NAMES
from ui.settings import FLAG_COUNT_OPTIONS, LEVEL_LABELS, GameSettings
from ui.theme import (
    BUTTON_TEXT_SIZE, CONTENT_WIDTH, CORNER_RADIUS, COUNT_BUTTON_WIDTH, CREAM, FADED, GAP,
    HALF_BUTTON_WIDTH, HEART_RED, INK, LABEL_SIZE, LEATHER, NUMBER_FONT,
    RECORD_LABEL_SPACING, RECORD_LABEL_WIDTH, SETUP_GAP, SUBTITLE_SIZE, THIRD_BUTTON_WIDTH,
    TROPHY_SIZE,
)
from ui.widgets import ink_text, option_button, screen, styled_button

ALL_REGIONS = "All"  # the dropdown's "every continent" option


class SetupScreen:
    """One per mode. Its buttons are created once and kept, so the screen remembers
    the player's choices and can restyle them when one changes.

    on_next() opens page 2; on_start(settings) is called when a count is tapped."""

    def __init__(self, mode, title, count_question, store, on_next, on_start, on_home):
        self.mode = mode
        self.title = title
        self.count_question = count_question
        self.store = store
        self.on_next = on_next
        self.on_start = on_start
        self.on_home = on_home
        self.level = 1
        self.unlimited_lives = False
        self.region = None  # a continent, or None for all of them

        # Page 1. Picking a continent fades the level buttons: it ignores the level.
        self.region_dropdown = ft.Dropdown(
            value=ALL_REGIONS,
            options=[self._region_option(name) for name in [ALL_REGIONS, *REGION_NAMES]],
            on_select=self.pick_region,
            width=CONTENT_WIDTH,
            text_size=BUTTON_TEXT_SIZE,
            color=CREAM,
            bgcolor=LEATHER,
            filled=True,
            fill_color=LEATHER,
            border_color=INK,
            border_radius=CORNER_RADIUS,
        )
        self.level_buttons = {
            number: option_button(label, self._level_handler(number), THIRD_BUTTON_WIDTH)
            for number, label in LEVEL_LABELS.items()
        }

        # Page 2.
        self.summary_text = ink_text("", LABEL_SIZE)  # what page 1 chose, e.g. "Europe"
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

        self._paint_levels()
        self.pick_lives(False)

    @staticmethod
    def _region_option(name):
        # Same text size as the buttons, so the open menu matches the closed box.
        return ft.DropdownOption(
            key=name,
            content=ft.Text(name, size=BUTTON_TEXT_SIZE, weight=ft.FontWeight.BOLD, color=CREAM),
        )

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
        return GameSettings(self.mode, self.level, count, self.unlimited_lives, self.region)

    # --- page 1 -------------------------------------------------------------------------

    def pick_level(self, number):
        self.level = number
        self._paint_levels()
        self._go_to_options()

    def pick_region(self, e):
        value = self.region_dropdown.value
        self.region = None if value == ALL_REGIONS else value
        self._paint_levels()
        if self.region is not None:
            self._go_to_options()  # a continent is a full choice; "All" waits for a level

    def _paint_levels(self):
        # With a continent the level doesn't apply: all level buttons fade and
        # stop responding. With "All", only the chosen level is fully visible.
        for each, button in self.level_buttons.items():
            button.disabled = self.region is not None
            if self.region is not None:
                button.opacity = FADED
            else:
                button.opacity = 1 if each == self.level else FADED

    def _go_to_options(self):
        self.summary_text.value = self.region or LEVEL_LABELS[self.level]
        self.refresh_records()
        self.on_next()

    # --- page 2 -------------------------------------------------------------------------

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

    # --- the two pages ------------------------------------------------------------------

    def view(self):
        """Page 1: which countries."""
        return screen(
            f"/{self.mode}",
            [
                ink_text("Continent?", SUBTITLE_SIZE),
                self.region_dropdown,
                ink_text("or a level for all of them", LABEL_SIZE),
                ft.Row(
                    controls=list(self.level_buttons.values()),
                    spacing=GAP,
                    alignment=ft.MainAxisAlignment.CENTER,
                ),
            ],
            title=self.title,
            on_home=self.on_home,
            vertical_alignment=ft.MainAxisAlignment.CENTER,
            spacing=SETUP_GAP * 2,
        )

    def options_view(self):
        """Page 2: how to play, and how many."""
        return screen(
            f"/{self.mode}/options",
            [
                self.summary_text,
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
