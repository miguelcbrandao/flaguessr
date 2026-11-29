"""Building blocks shared by several screens: buttons, text and the screen frame."""

import flet as ft

from ui.theme import (
    BUTTON_HEIGHT, BUTTON_ICON_SIZE, BUTTON_TEXT_SIZE, BUTTON_WIDTH, CHOICE_HEIGHT,
    CHOICE_MAX_LINES, CHOICE_TEXT_SIZE, CREAM, HALF_BUTTON_WIDTH, INK, LEATHER, PARCHMENT,
    button_style, choice_style,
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


def choice_button(on_click):
    """An answer button: same size for every country; a name that doesn't fit in
    CHOICE_MAX_LINES lines is shortened with "…" instead of growing the button."""
    return ft.Button(
        content=ft.Text(
            "",
            size=CHOICE_TEXT_SIZE,
            weight=ft.FontWeight.BOLD,
            text_align=ft.TextAlign.CENTER,
            max_lines=CHOICE_MAX_LINES,
            overflow=ft.TextOverflow.ELLIPSIS,
        ),
        width=HALF_BUTTON_WIDTH,
        height=CHOICE_HEIGHT,
        on_click=on_click,
        style=choice_style(LEATHER),
    )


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


def ink_text(value, size, **kwargs):
    """Bold ink-colored text on the parchment: titles, labels, messages."""
    return ft.Text(value, size=size, weight=ft.FontWeight.BOLD, color=INK, **kwargs)


def screen(route, controls, title=None, on_home=None, **kwargs):
    """A full screen (Flet View) on the parchment background.

    With a `title`, it gets the leather top bar with a home button on the right;
    the back arrow on the left appears by itself when there is a screen below."""
    appbar = None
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
