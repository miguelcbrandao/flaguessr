"""The Settings screen. A side bar switches between two pages:

- General:    language, colorblind mode, answer speed, deleting the records.
- Appearance: the themes, as cards two to a row.

New settings go here as more sections; each one reads and saves its value
through PreferenceStore (ui/preferences.py).
"""

import asyncio

import flet as ft

import i18n
from i18n import LANGUAGES, t
from ui import theme
from ui.preferences import FEEDBACK_SPEEDS
from ui.theme import (
    CORNER_RADIUS, HINT_SIZE, LABEL_SIZE, MAIN_FONT, SETUP_GAP, SUBTITLE_SIZE,
    THEMES, palette, paper,
)
from ui.widgets import ink_text, option_button, screen, styled_button

SETTINGS_WIDTH = 260  # the page beside the side bar; fits a 360-wide phone
SETTINGS_GAP = 10
THEME_CARD_HEIGHT = 150
SWATCH_SIZE = 18  # the color dots on a theme card
SECTIONS = ("general", "appearance")  # the side bar, top to bottom


class SettingsScreen:
    def __init__(self, page, preferences, stores, on_records_cleared, on_change, on_home):
        self.page = page
        self.preferences = preferences
        self.stores = stores  # records, progress, mistakes: "Delete records" clears all
        self.on_records_cleared = on_records_cleared  # e.g. refresh the setup screens
        self.on_change = on_change  # language or theme changed: rebuilds every screen
        self.on_home = on_home
        self.section = "general"  # main.py keeps it across a rebuild

        # One option per language, each named in that language ("Português"):
        # a list that keeps working as more languages are added.
        self.language_dropdown = ft.Dropdown(
            value=i18n.language,
            options=[
                ft.DropdownOption(
                    key=code,
                    text=name,  # what the closed box shows (otherwise the key, "pt")
                    content=ft.Text(name, size=LABEL_SIZE, weight=ft.FontWeight.BOLD,
                                    color=palette.on_primary),
                )
                for code, name in LANGUAGES.items()
            ],
            on_select=self.pick_language,
            width=SETTINGS_WIDTH,
            text_size=LABEL_SIZE,
            color=palette.on_primary,
            bgcolor=palette.primary,
            filled=True,
            fill_color=palette.primary,
            border_color=palette.border,
            border_radius=CORNER_RADIUS,
        )
        self.colorblind_switch = ft.Switch(
            value=preferences.colorblind, active_color=palette.correct,
            on_change=self.toggle_colorblind,
        )
        # The speed labels ("Fast") are stored keys; only what's shown is translated.
        option_width = (SETTINGS_WIDTH - 2 * SETTINGS_GAP) // 3
        self.speed_buttons = {
            label: option_button(
                t(f"speed.{label.lower()}"), self._speed_handler(label), option_width
            )
            for label in FEEDBACK_SPEEDS
        }
        self.reset_button = styled_button(
            t("settings.delete"), palette.wrong, on_click=self.confirm_reset,
            width=SETTINGS_WIDTH,
        )
        self.reset_done = ink_text(t("settings.deleted"), HINT_SIZE, visible=False)
        self.body = ft.Container(expand=True, alignment=ft.Alignment.TOP_CENTER)
        self.refresh()

    def refresh(self):
        """Show the saved values (they load after the screen is built)."""
        self.language_dropdown.value = i18n.language
        self.colorblind_switch.value = self.preferences.colorblind
        for label, button in self.speed_buttons.items():
            button.opacity = 1 if label == self.preferences.feedback_speed else palette.faded

    # --- handlers -----------------------------------------------------------------------

    def pick_section(self, e):
        self.section = SECTIONS[e.control.selected_index]
        self.body.content = self._page()

    async def pick_language(self, e):
        if self.language_dropdown.value != i18n.language:
            await self.preferences.set_language(self.language_dropdown.value)
            await self.on_change()

    def _theme_handler(self, name):
        # A zero-argument async handler that knows its option (see setup_screen.py).
        async def on_click():
            if name != theme.theme_name:
                await self.preferences.set_theme(name)
                await self.on_change()
        return on_click

    async def toggle_colorblind(self, e):
        await self.preferences.set_colorblind(self.colorblind_switch.value)

    def _speed_handler(self, label):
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
        await asyncio.gather(*(store.clear() for store in self.stores))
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
            width=SETTINGS_WIDTH,
            spacing=6,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            controls=controls,
        )

    def _rows(self, controls):
        """`controls` two (or three) to a row, centered."""
        per_row = 3 if len(controls) == 3 else 2
        return ft.Column(
            spacing=SETTINGS_GAP,
            controls=[
                ft.Row(controls=controls[i:i + per_row], spacing=SETTINGS_GAP,
                       alignment=ft.MainAxisAlignment.CENTER)
                for i in range(0, len(controls), per_row)
            ],
        )

    def _theme_card(self, name):
        # A small preview of the theme: its paper, its name in its own ink, and a
        # few of its colors. The theme in use has a thick accent border.
        colors = THEMES[name]
        chosen = name == theme.theme_name
        return ft.Container(
            width=(SETTINGS_WIDTH - SETTINGS_GAP) // 2,
            height=THEME_CARD_HEIGHT,
            image=paper(name),
            border=ft.Border.all(4 if chosen else 1, palette.accent if chosen else palette.border),
            border_radius=CORNER_RADIUS,
            alignment=ft.Alignment.CENTER,
            on_click=self._theme_handler(name),
            content=ft.Column(
                alignment=ft.MainAxisAlignment.CENTER,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ink_text(t(f"theme.{name}"), LABEL_SIZE, color=colors.text_primary),
                    ft.Row(
                        alignment=ft.MainAxisAlignment.CENTER,
                        spacing=4,
                        controls=[
                            ft.Container(
                                width=SWATCH_SIZE, height=SWATCH_SIZE, bgcolor=color,
                                border_radius=SWATCH_SIZE // 2,
                                border=ft.Border.all(1, colors.border),
                            )
                            for color in (colors.primary, colors.surface, colors.accent,
                                          colors.correct, colors.wrong)
                        ],
                    ),
                ],
            ),
        )

    def _page(self):
        """The controls of the page chosen in the side bar."""
        if self.section == "appearance":
            sections = [
                self._section(t("settings.theme"),
                              self._rows([self._theme_card(name) for name in THEMES])),
            ]
        else:
            self.reset_done.visible = False  # only right after deleting
            sections = [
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
                self._section(t("settings.speed"),
                              self._rows(list(self.speed_buttons.values())),
                              t("settings.speed_hint")),
                self._section(
                    t("settings.records"),
                    ft.Column(horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                              controls=[self.reset_button, self.reset_done]),
                    t("settings.records_hint"),
                ),
            ]
        # Scrolls when the sections don't fit (small phones, longer languages).
        return ft.Column(sections, spacing=SETUP_GAP * 2, scroll=ft.ScrollMode.AUTO,
                         horizontal_alignment=ft.CrossAxisAlignment.CENTER)

    def view(self):
        self.body.content = self._page()
        text_style = ft.TextStyle(color=palette.text_primary, weight=ft.FontWeight.BOLD,
                                  font_family=MAIN_FONT)
        rail = ft.NavigationRail(
            selected_index=SECTIONS.index(self.section),
            label_type=ft.NavigationRailLabelType.ALL,
            bgcolor=ft.Colors.TRANSPARENT,
            indicator_color=palette.primary,
            selected_label_text_style=text_style,
            unselected_label_text_style=text_style,
            on_change=self.pick_section,
            destinations=[
                ft.NavigationRailDestination(
                    icon=ft.Icon(icon, color=palette.text_primary),
                    selected_icon=ft.Icon(icon, color=palette.on_primary),
                    label=t(f"settings.{section}"),
                )
                for section, icon in zip(SECTIONS, (ft.Icons.TUNE, ft.Icons.PALETTE))
            ],
        )
        return screen(
            "/settings",
            [ft.Row(expand=True, vertical_alignment=ft.CrossAxisAlignment.START, controls=[
                rail, ft.VerticalDivider(width=1, color=palette.border), self.body,
            ])],
            title=t("settings.title"),
            on_home=self.on_home,
            padding=ft.Padding.only(top=12),
        )
