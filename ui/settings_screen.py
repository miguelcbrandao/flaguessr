"""The Settings screen: colorblind mode, feedback speed, deleting the records.

New settings go here as more sections; each one reads and saves its value
through PreferenceStore (ui/preferences.py).
"""

import flet as ft

from ui.preferences import FEEDBACK_SPEEDS
from ui.theme import (
    CONTENT_WIDTH, FADED, GAP, HINT_SIZE, INK, LABEL_SIZE, MOSS, SETUP_GAP, SUBTITLE_SIZE,
    THIRD_BUTTON_WIDTH, WAX_RED,
)
from ui.widgets import ink_text, option_button, screen, styled_button


class SettingsScreen:
    def __init__(self, page, preferences, records, progress, on_records_cleared, on_home):
        self.page = page
        self.preferences = preferences
        self.records = records
        self.progress = progress  # cleared together with the records
        self.on_records_cleared = on_records_cleared  # e.g. refresh the setup screens
        self.on_home = on_home

        self.colorblind_switch = ft.Switch(
            value=preferences.colorblind, active_color=MOSS, on_change=self.toggle_colorblind
        )
        self.speed_buttons = {
            label: option_button(label, self._speed_handler(label), THIRD_BUTTON_WIDTH)
            for label in FEEDBACK_SPEEDS
        }
        self.reset_button = styled_button("Delete records", WAX_RED, on_click=self.confirm_reset)
        self.reset_done = ink_text("Records and progress deleted.", HINT_SIZE, visible=False)
        self.refresh()

    def refresh(self):
        """Show the saved values (they load after the screen is built)."""
        self.colorblind_switch.value = self.preferences.colorblind
        for label, button in self.speed_buttons.items():
            button.opacity = 1 if label == self.preferences.feedback_speed else FADED

    # --- handlers -----------------------------------------------------------------------

    async def toggle_colorblind(self, e):
        await self.preferences.set_colorblind(self.colorblind_switch.value)

    def _speed_handler(self, label):
        # A zero-argument async handler that knows its option (see setup_screen.py).
        async def on_click():
            await self.preferences.set_feedback_speed(label)
            self.refresh()
        return on_click

    def confirm_reset(self):
        # Deleting can't be undone, so ask first.
        self.dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text("Delete all records?"),
            content=ft.Text(
                "Every high score and all your progress, in every mode, will be lost. "
                "This can't be undone."
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda: self.page.pop_dialog()),
                ft.TextButton("Delete", on_click=self.reset_records),
            ],
        )
        self.page.show_dialog(self.dialog)

    async def reset_records(self):
        await self.records.clear()
        await self.progress.clear()
        self.on_records_cleared()
        self.page.pop_dialog()
        self.reset_done.visible = True
        self.page.update()

    # --- layout -------------------------------------------------------------------------

    def _section(self, title, hint, control):
        return ft.Column(
            width=CONTENT_WIDTH,
            spacing=6,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ink_text(title, SUBTITLE_SIZE),
                ink_text(hint, HINT_SIZE, text_align=ft.TextAlign.CENTER),
                control,
            ],
        )

    def view(self):
        self.reset_done.visible = False  # only right after deleting
        return screen(
            "/settings",
            [
                self._section(
                    "Colorblind mode",
                    "Marks answers with ✓ and ✗, not only green and red.",
                    ft.Row(
                        alignment=ft.MainAxisAlignment.CENTER,
                        controls=[ink_text("Off", LABEL_SIZE), self.colorblind_switch,
                                  ink_text("On", LABEL_SIZE)],
                    ),
                ),
                self._section(
                    "Answer speed",
                    "How long the right answer stays on screen.",
                    ft.Row(
                        controls=list(self.speed_buttons.values()),
                        spacing=GAP,
                        alignment=ft.MainAxisAlignment.CENTER,
                    ),
                ),
                self._section(
                    "Records",
                    "Delete every high score and your progress.",
                    ft.Column(
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[self.reset_button, self.reset_done],
                    ),
                ),
            ],
            title="Settings",
            on_home=self.on_home,
            vertical_alignment=ft.MainAxisAlignment.CENTER,
            spacing=SETUP_GAP * 2,
        )
