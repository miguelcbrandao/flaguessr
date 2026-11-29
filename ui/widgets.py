"""Building blocks shared by several screens: buttons, text and the screen frame."""

import flet as ft

from ui.theme import (
    BUTTON_HEIGHT, BUTTON_ICON_SIZE, BUTTON_TEXT_SIZE, BUTTON_WIDTH, CHOICE_HEIGHT,
    CHOICE_MARK_SIZE, CHOICE_MAX_LINES, CHOICE_PADDING, CHOICE_TEXT_SIZE,
    FLAG_CHOICE_HEIGHT, FLAG_CHOICE_MARGIN, HALF_BUTTON_WIDTH, PULSE_MS, SHAKE_MS,
    button_style, choice_style, palette, paper,
)


def styled_button(label, fill=None, on_click=None, visible=True, disabled=False,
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
        style=button_style(fill),
    )


class ChoiceButton(ft.Button):

    def __init__(self, on_click):
        self.label = ft.Text(
            "",
            size=CHOICE_TEXT_SIZE,
            weight=ft.FontWeight.BOLD,
            text_align=ft.TextAlign.CENTER,
            max_lines=CHOICE_MAX_LINES,
            overflow=ft.TextOverflow.ELLIPSIS,
        )
        self.flag = ft.Image(src="flags/br.png", fit=ft.BoxFit.CONTAIN, visible=False)
        self.mark = ft.Icon(ft.Icons.CHECK, size=CHOICE_MARK_SIZE, visible=False)
        self.stack = ft.Stack(
            width=HALF_BUTTON_WIDTH - 2 * CHOICE_PADDING,
            height=CHOICE_HEIGHT,
            controls=[
                ft.Container(
                    content=self.label, alignment=ft.Alignment.CENTER,
                    left=0, right=0, top=0, bottom=0,
                ),
                ft.Container(
                    content=self.flag, alignment=ft.Alignment.CENTER,
                    left=0, right=0, top=FLAG_CHOICE_MARGIN, bottom=FLAG_CHOICE_MARGIN,
                ),
                ft.Container(content=self.mark, left=0, top=4),
            ],
        )
        super().__init__(
            content=self.stack,
            width=HALF_BUTTON_WIDTH,
            height=CHOICE_HEIGHT,
            on_click=on_click,
            style=choice_style(),
            animate_scale=ft.Animation(PULSE_MS, ft.AnimationCurve.EASE_OUT),
            animate_offset=ft.Animation(SHAKE_MS, ft.AnimationCurve.EASE_IN_OUT),
        )

    def show(self, text=None, flag=None):
        self.label.visible = flag is None
        self.flag.visible = flag is not None
        if flag is None:
            self.label.value = text
        else:
            self.flag.src = flag
        self.height = self.stack.height = (
            CHOICE_HEIGHT if flag is None else FLAG_CHOICE_HEIGHT
        )

    def show_mark(self, icon=None):
        """Show ✓ (ft.Icons.CHECK) or ✗ (ft.Icons.CLOSE) in the corner; None hides it."""
        self.mark.visible = icon is not None
        if icon is not None:
            self.mark.icon = icon


def option_button(label, on_click, width):
    return ft.Button(
        content=ft.Text(label, size=CHOICE_TEXT_SIZE, weight=ft.FontWeight.BOLD),
        width=width,
        height=BUTTON_HEIGHT,
        on_click=on_click,
        style=choice_style(),
    )


def flag_src(country):
    return f"flags/{country.code.lower()}.png"


def ink_text(value, size, color=None, **kwargs):
    color = color or palette.text_primary
    return ft.Text(value, size=size, weight=ft.FontWeight.BOLD, color=color, **kwargs)


def screen(route, controls, title=None, on_home=None, appbar=None, **kwargs):
    if title:
        appbar = ft.AppBar(
            title=ft.Text(title, weight=ft.FontWeight.BOLD),
            center_title=True,
            bgcolor=palette.primary,
            color=palette.on_primary,
            actions=[ft.IconButton(ft.Icons.HOME, on_click=on_home)],
        )
    return ft.View(
        route=route,
        decoration=ft.BoxDecoration(image=paper()),
        bgcolor=ft.Colors.TRANSPARENT,
        appbar=appbar,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        controls=controls,
        **kwargs,
    )
