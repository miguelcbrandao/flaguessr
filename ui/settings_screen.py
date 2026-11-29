"""The Settings screen: language, colorblind mode, feedback speed, deleting the records.

New settings go here as more sections; each one reads and saves its value
through PreferenceStore (ui/preferences.py).
"""

import flet as ft

import i18n
from i18n import LANGUAGES, t
from ui.preferences import FEEDBACK_SPEEDS
from ui.theme import (
    CONTENT_WIDTH, CORNER_RADIUS, CREAM, FADED, GAP, HINT_SIZE, INK, LABEL_SIZE, LEATHER,
    MOSS, SETUP_GAP, SUBTITLE_SIZE, THIRD_BUTTON_WIDTH, WAX_RED,
)
from ui.widgets import ink_text, option_button, screen, styled_button


class SettingsScreen:
    def __init__(self, page, preferences, records, progress, on_records_cleared,
                 on_language_change, on_home):
        self.page = page
        self.preferences = preferences
        self.records = records
        self.progress = progress  # cleared together with the records
        self.on_records_cleared = on_records_cleared  # e.g. refresh the setup screens
        self.on_language_change = on_language_change  # rebuilds every screen
        self.on_home = on_home

        # One option per language, each named in that language ("Português"):
        # a list that keeps working as more languages are added.
        self.language_dropdown = ft.Dropdown(
            value=i18n.language,
            options=[
                ft.DropdownOption(
                    key=code,
                    text=name,  # what the closed box shows (otherwise the key, "pt")
                    content=ft.Text(name, size=LABEL_SIZE, weight=ft.FontWeight.BOLD,
                                    color=CREAM),
                )
                for code, name in LANGUAGES.items()
            ],
            on_select=self.pick_language,
            width=CONTENT_WIDTH,
            text_size=LABEL_SIZE,
            color=CREAM,
            bgcolor=LEATHER,
            filled=True,
            fill_color=LEATHER,
            border_color=INK,
            border_radius=CORNER_RADIUS,
        )
        self.colorblind_switch = ft.Switch(
            value=preferences.colorblind, active_color=MOSS, on_change=self.toggle_colorblind
        )
        # The speed labels ("Fast") are stored keys; only what's shown is translated.
        self.speed_buttons = {
            label: option_button(
                t(f"speed.{label.lower()}"), self._speed_handler(label), THIRD_BUTTON_WIDTH
            )
            for label in FEEDBACK_SPEEDS
        }
        self.reset_button = styled_button(
            t("settings.delete"), WAX_RED, on_click=self.confirm_reset
        )
        self.reset_done = ink_text(t("settings.deleted"), HINT_SIZE, visible=False)
        self.refresh()

    def refresh(self):
        """Show the saved values (they load after the screen is built)."""
        self.language_dropdown.value = i18n.language
        self.colorblind_switch.value = self.preferences.colorblind
        for label, button in self.speed_buttons.items():
            button.opacity = 1 if label == self.preferences.feedback_speed else FADED

    # --- handlers -----------------------------------------------------------------------

    async def pick_language(self, e):
        code = self.language_dropdown.value
        if code == i18n.language:
            return
        await self.preferences.set_language(code)
        await self.on_language_change(code)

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
            title=ft.Text(t("settings.dialog_title")),
            content=ft.Text(t("settings.dialog_text")),
            actions=[
                ft.TextButton(t("settings.cancel"), on_click=lambda: self.page.pop_dialog()),
                ft.TextButton(t("settings.confirm_delete"), on_click=self.reset_records),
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

    def _section(self, title, control, hint=None):
        # A title, an optional one-line explanation, and the setting itself.
        controls = [ink_text(title, SUBTITLE_SIZE)]
        if hint:
            controls.append(ink_text(hint, HINT_SIZE, text_align=ft.TextAlign.CENTER))
        controls.append(control)
        return ft.Column(
            width=CONTENT_WIDTH,
            spacing=6,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            controls=controls,
        )

    def _option_row(self, buttons):
        return ft.Row(
            controls=list(buttons.values()), spacing=GAP, alignment=ft.MainAxisAlignment.CENTER
        )

    def view(self):
        self.reset_done.visible = False  # only right after deleting
        return screen(
            "/settings",
            [
                self._section(t("settings.language"), self.language_dropdown),
                self._section(
                    t("settings.colorblind"),
                    ft.Row(
                        alignment=ft.MainAxisAlignment.CENTER,
                        controls=[ink_text(t("settings.off"), LABEL_SIZE),
                                  self.colorblind_switch,
                                  ink_text(t("settings.on"), LABEL_SIZE)],
                    ),
                    t("settings.colorblind_hint"),
                ),
                self._section(
                    t("settings.speed"),
                    self._option_row(self.speed_buttons),
                    t("settings.speed_hint"),
                ),
                self._section(
                    t("settings.records"),
                    ft.Column(
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[self.reset_button, self.reset_done],
                    ),
                    t("settings.records_hint"),
                ),
            ],
            title=t("settings.title"),
            on_home=self.on_home,
            vertical_alignment=ft.MainAxisAlignment.CENTER,
            spacing=SETUP_GAP * 2,
            # Scrolls when the sections don't fit (small phones, longer languages).
            scroll=ft.ScrollMode.AUTO,
        )
