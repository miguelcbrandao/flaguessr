import asyncio

import flet as ft

import i18n
from i18n import LANGUAGES, t
from ui import theme
from ui.preferences import FEEDBACK_SPEEDS, LAYOUTS
from ui.sound import play
from ui.theme import (
    BRIGHTNESSES, CORNER_RADIUS, HINT_SIZE, LABEL_SIZE, SETUP_GAP, STYLES, SUBTITLE_SIZE,
    THEME_FONTS, THEMES, brightness_of, palette, paper, style_of, theme_for,
)
from ui.widgets import ink_text, option_button, screen, styled_button, with_sfx

RAIL_WIDTH = 56
PAGE_PADDING = 12
SETTINGS_GAP = 10
STYLE_CARD_HEIGHT = 130
SECTIONS = ("general", "appearance")


class SettingsScreen:
    def __init__(self, page, preferences, stores, on_records_cleared, on_change, on_home):
        self.page = page
        self.preferences = preferences
        self.stores = stores
        self.on_records_cleared = on_records_cleared
        self.on_change = on_change
        self.on_home = on_home
        self.section = "general"

        self.language_dropdown = ft.Dropdown(
            value=i18n.language,
            options=[
                ft.DropdownOption(
                    key=code,
                    text=name,
                    content=ft.Text(name, size=LABEL_SIZE, weight=ft.FontWeight.BOLD,
                                    color=palette.on_primary),
                )
                for code, name in LANGUAGES.items()
            ],
            on_select=self.pick_language,
            expand=True,
            text_size=LABEL_SIZE,
            color=palette.on_primary,
            bgcolor=palette.primary,
            filled=True,
            fill_color=palette.primary,
            border_color=palette.border,
            border_radius=CORNER_RADIUS,
        )
        self.volume_label = ink_text("", LABEL_SIZE, role="number")
        self.volume_slider = ft.Slider(
            min=0, max=100, divisions=20, expand=True,
            value=round(preferences.sfx_volume * 100),
            active_color=palette.primary, inactive_color=palette.track,
            thumb_color=palette.primary,
            on_change=self.slide_volume, on_change_end=self.set_volume,
        )
        self.colorblind_switch = ft.Switch(
            value=preferences.colorblind, active_color=palette.correct,
            on_change=self.toggle_colorblind,
        )
        self.speed_buttons = {
            label: option_button(t(f"speed.{label.lower()}"), self._speed_handler(label), None)
            for label in FEEDBACK_SPEEDS
        }
        self.layout_buttons = {
            layout: option_button(t(f"layout.{layout}"), self._layout_handler(layout), None)
            for layout in LAYOUTS
        }
        self.brightness_buttons = {
            brightness: option_button(t(f"brightness.{brightness}"),
                                      self._brightness_handler(brightness), None)
            for brightness in BRIGHTNESSES
        }
        self.reset_button = styled_button(
            t("settings.delete"), palette.wrong, on_click=self.confirm_reset, width=None,
        )
        self.reset_done = ink_text(t("settings.deleted"), HINT_SIZE, visible=False)
        self.body = ft.Container(
            expand=True, padding=ft.Padding.symmetric(horizontal=PAGE_PADDING, vertical=0)
        )
        self.refresh()

    def refresh(self):
        """Show the saved values (they load after the screen is built)."""
        self.language_dropdown.value = i18n.language
        self.volume_slider.value = round(self.preferences.sfx_volume * 100)
        self.volume_label.value = f"{round(self.volume_slider.value)}%"
        self.colorblind_switch.value = self.preferences.colorblind
        for label, button in self.speed_buttons.items():
            button.opacity = 1 if label == self.preferences.feedback_speed else palette.faded
        for layout, button in self.layout_buttons.items():
            button.opacity = 1 if layout == self.preferences.layout else palette.faded
        for brightness, button in self.brightness_buttons.items():
            chosen = brightness == brightness_of(theme.theme_name)
            button.opacity = 1 if chosen else palette.faded

    def pick_section(self, e):
        play("click")
        self.section = SECTIONS[e.control.selected_index]
        self.body.content = self._page()

    async def pick_language(self, e):
        if self.language_dropdown.value != i18n.language:
            play("click")
            await self.preferences.set_language(self.language_dropdown.value)
            await self.on_change()

    async def pick_theme(self, name):
        if name != theme.theme_name:
            await self.preferences.set_theme(name)
            await self.on_change()

    def _style_handler(self, style):
        async def on_click():
            play("click")
            await self.pick_theme(theme_for(style, brightness_of(theme.theme_name)))
        return on_click

    def _brightness_handler(self, brightness):
        async def on_click():
            await self.pick_theme(theme_for(style_of(theme.theme_name), brightness))
        return on_click

    def slide_volume(self, e):
        self.volume_label.value = f"{round(self.volume_slider.value)}%"

    async def set_volume(self, e):
        await self.preferences.set_sfx_volume(self.volume_slider.value / 100)
        play("confirmation")  # a sample at the new volume

    async def toggle_colorblind(self, e):
        play("click")
        await self.preferences.set_colorblind(self.colorblind_switch.value)

    def _layout_handler(self, layout):
        async def on_click():
            await self.preferences.set_layout(layout)
            self.refresh()
        return on_click

    def _speed_handler(self, label):
        async def on_click():
            await self.preferences.set_feedback_speed(label)
            self.refresh()
        return on_click

    def confirm_reset(self):
        self.dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text(t("settings.dialog_title")),
            content=ft.Text(t("settings.dialog_text")),
            actions=[
                ft.TextButton(t("settings.cancel"),
                              on_click=with_sfx(lambda: self.page.pop_dialog(), "click")),
                ft.TextButton(t("settings.confirm_delete"),
                              on_click=with_sfx(self.reset_records, "click")),
            ],
        )
        self.page.show_dialog(self.dialog)

    async def reset_records(self):
        await asyncio.gather(*(store.clear() for store in self.stores))
        self.on_records_cleared()
        self.page.pop_dialog()
        self.reset_done.visible = True
        self.page.update()

    def _section(self, title, control):
        return ft.Column(
            spacing=6,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            controls=[ink_text(title, SUBTITLE_SIZE, text_align=ft.TextAlign.CENTER), control],
        )

    def _rows(self, controls):
        """`controls` two (or three) to a row, sharing the row's width equally."""
        per_row = 3 if len(controls) == 3 else 2
        for control in controls:
            control.expand = True
        return ft.Column(
            spacing=SETTINGS_GAP,
            controls=[
                ft.Row(controls=controls[i:i + per_row], spacing=SETTINGS_GAP,
                       alignment=ft.MainAxisAlignment.CENTER)
                for i in range(0, len(controls), per_row)
            ],
        )

    def _style_card(self, style):
        """Preview in the current brightness: background, primary pill, name in its font."""
        name = theme_for(style, brightness_of(theme.theme_name))
        colors = THEMES[name]
        fonts = THEME_FONTS[style]
        bold = ft.FontWeight.BOLD if fonts.title_bold == fonts.title else ft.FontWeight.NORMAL
        chosen = style == style_of(theme.theme_name)
        return ft.Container(
            height=STYLE_CARD_HEIGHT,
            image=paper(name),
            border=ft.Border.all(4 if chosen else 1, palette.accent if chosen else palette.border),
            border_radius=CORNER_RADIUS,
            alignment=ft.Alignment.CENTER,
            on_click=self._style_handler(style),
            content=ft.Column(
                alignment=ft.MainAxisAlignment.CENTER,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=10,
                controls=[
                    ft.Text(t(f"style.{style}"), size=LABEL_SIZE, color=colors.text_primary,
                            font_family=fonts.title_bold, weight=bold),
                    ft.Container(width=64, height=20, border_radius=999, bgcolor=colors.primary),
                ],
            ),
        )

    def _switch_row(self, switch):
        return ft.Row(
            alignment=ft.MainAxisAlignment.CENTER,
            controls=[ink_text(t("settings.off"), LABEL_SIZE), switch,
                      ink_text(t("settings.on"), LABEL_SIZE)],
        )

    def _page(self):
        """The controls of the page chosen in the side bar."""
        if self.section == "appearance":
            sections = [
                self._section(t("settings.style"),
                              self._rows([self._style_card(style) for style in STYLES])),
                self._section(t("settings.brightness"),
                              self._rows(list(self.brightness_buttons.values()))),
                self._section(t("settings.layout"),
                              self._rows(list(self.layout_buttons.values()))),
            ]
        else:
            self.reset_done.visible = False
            sections = [
                self._section(t("settings.language"), self.language_dropdown),
                self._section(t("settings.sound"), ft.Row(
                    [ft.Icon(ft.Icons.VOLUME_UP, color=palette.text_primary),
                     self.volume_slider, self.volume_label],
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                )),
                self._section(t("settings.colorblind"), self._switch_row(self.colorblind_switch)),
                self._section(t("settings.speed"), self._rows(list(self.speed_buttons.values()))),
                self._section(
                    t("settings.records"),
                    ft.Column(horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                              controls=[self.reset_button, self.reset_done]),
                ),
            ]
        return ft.Column(sections, spacing=SETUP_GAP * 2, scroll=ft.ScrollMode.AUTO,
                         horizontal_alignment=ft.CrossAxisAlignment.STRETCH)

    def view(self):
        self.body.content = self._page()
        rail = ft.NavigationRail(
            selected_index=SECTIONS.index(self.section),
            label_type=ft.NavigationRailLabelType.NONE,
            min_width=RAIL_WIDTH,
            bgcolor=ft.Colors.TRANSPARENT,
            indicator_color=palette.primary,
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
            padding=ft.Padding.only(top=12),
        )
