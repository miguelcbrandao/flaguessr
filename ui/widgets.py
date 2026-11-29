"""Building blocks shared by several screens: buttons, text and the screen frame."""

import flet as ft

from ui.theme import (
    BUTTON_HEIGHT, BUTTON_ICON_SIZE, BUTTON_TEXT_SIZE, BUTTON_WIDTH, CHOICE_HEIGHT,
    CHOICE_MARK_SIZE, CHOICE_MAX_LINES, CHOICE_PADDING, CHOICE_TEXT_SIZE, CREAM,
    HALF_BUTTON_WIDTH, INK, LEATHER, PARCHMENT, PULSE_MS, SHAKE_MS, button_style,
    choice_style,
)


def styled_button(label, color=LEATHER, on_click=None, visible=True, disabled=False,
                  width=BUTTON_WIDTH, icon=None):
    """The standard button. With `icon`, it shows only that icon (label is unused)."""
    if icon:
        content = ft.Icon(icon, size=BUTTON_ICON_SIZE)
    else:
        content = ft.Text(label, size=BUTTON_TEXT_SIZE, weight=ft.FontWeight.BOLD)
    return ft.Button(
        content=content,
        width=width,
        height=BUTTON_HEIGHT,
        on_click=on_click,
        visible=visible,
        disabled=disabled,
        style=button_style(color),
    )


class ChoiceButton(ft.Button):
    """An answer button: same size for every country; a name that doesn't fit in
    CHOICE_MAX_LINES lines is shortened with "…" instead of growing the button.

    It can also show a small ✓ / ✗ mark in its corner (colorblind mode), on top
    of the name so the name stays centered."""

    def __init__(self, on_click):
        self.label = ft.Text(
            "",
            size=CHOICE_TEXT_SIZE,
            weight=ft.FontWeight.BOLD,
            text_align=ft.TextAlign.CENTER,
            max_lines=CHOICE_MAX_LINES,
            overflow=ft.TextOverflow.ELLIPSIS,
        )
        self.mark = ft.Icon(ft.Icons.CHECK, size=CHOICE_MARK_SIZE, visible=False)
        inner_width = HALF_BUTTON_WIDTH - 2 * CHOICE_PADDING
        super().__init__(
            content=ft.Stack(
                width=inner_width,
                height=CHOICE_HEIGHT,
                controls=[
                    ft.Container(
                        content=self.label, alignment=ft.Alignment.CENTER,
                        left=0, right=0, top=0, bottom=0,
                    ),
                    ft.Container(content=self.mark, left=0, top=4),
                ],
            ),
            width=HALF_BUTTON_WIDTH,
            height=CHOICE_HEIGHT,
            on_click=on_click,
            style=choice_style(LEATHER),
            # Changes to scale and offset animate (the pulse and the shake).
            animate_scale=ft.Animation(PULSE_MS, ft.AnimationCurve.EASE_OUT),
            animate_offset=ft.Animation(SHAKE_MS, ft.AnimationCurve.EASE_IN_OUT),
        )

    def show_mark(self, icon=None):
        """Show ✓ (ft.Icons.CHECK) or ✗ (ft.Icons.CLOSE) in the corner; None hides it."""
        self.mark.visible = icon is not None
        if icon is not None:
            self.mark.icon = icon


def option_button(label, on_click, width):
    """A narrow setup button (Easy / Medium / Hard): smaller text and padding than
    styled_button so three fit in one row."""
    return ft.Button(
        content=ft.Text(label, size=CHOICE_TEXT_SIZE, weight=ft.FontWeight.BOLD),
        width=width,
        height=BUTTON_HEIGHT,
        on_click=on_click,
        style=choice_style(LEATHER),
    )


def flag_src(country):
    """A country's flag image under assets/. PNGs rendered from flag_sources/ by
    tools/render_flags.py: the app's SVG reader drew some flags wrong."""
    return f"flags/{country.code.lower()}.png"


def ink_text(value, size, color=INK, **kwargs):
    """Bold text on the parchment (ink-colored unless `color` says otherwise):
    titles, labels, messages."""
    return ft.Text(value, size=size, weight=ft.FontWeight.BOLD, color=color, **kwargs)


def screen(route, controls, title=None, on_home=None, appbar=None, **kwargs):
    """A full screen (Flet View) on the parchment background.

    With a `title`, it gets the leather top bar with a home button on the right;
    the back arrow on the left appears by itself when there is a screen below.
    A ready-made `appbar` can be passed instead (the home screen's gear)."""
    if title:
        appbar = ft.AppBar(
            title=ft.Text(title, weight=ft.FontWeight.BOLD),
            center_title=True,
            bgcolor=LEATHER,
            color=CREAM,
            actions=[ft.IconButton(ft.Icons.HOME, on_click=on_home)],
        )
    return ft.View(
        route=route,
        decoration=PARCHMENT,
        bgcolor=ft.Colors.TRANSPARENT,
        appbar=appbar,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        controls=controls,
        **kwargs,
    )
