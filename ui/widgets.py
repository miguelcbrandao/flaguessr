import asyncio
import inspect

import flet as ft

from ui.sound import play
from ui.theme import (
    BUTTON_HEIGHT, BUTTON_ICON_SIZE, BUTTON_TEXT_SIZE, BUTTON_WIDTH, CHIP_OPACITY,
    CHOICE_MARK_SIZE, CHOICE_MAX_LINES, CHOICE_MIN_SIZE, CHOICE_TEXT_SIZE, CONTENT_WIDTH,
    CORNER_RADIUS, GRID_CHOICE_HEIGHT, GRID_CHOICE_MIN_SIZE, GRID_CHOICE_SIZE,
    HALF_BUTTON_WIDTH, HEADER_SIZE, LIST_CHOICE_HEIGHT, LIST_CHOICE_LINES,
    LIST_FLAG_CHOICE_HEIGHT, PULSE_MS, SECTION_SIZE, SHAKE_MS, SMALL_TEXT_SIZE,
    button_style, choice_style, fit_size, font, is_modern, palette, paper,
)

PRESS_MS = 90
GRID_LABEL_WIDTH = HALF_BUTTON_WIDTH - 20
LIST_LABEL_WIDTH = CONTENT_WIDTH - 68
HINT_FLAG_WIDTH, HINT_FLAG_HEIGHT = 30, 20
HINT_GAP = 8
HINT_TEXT_SIZE = 12
BIG_RADIUS = 22


def with_sfx(action, sfx="click"):
    """Wrap a sync or async click handler to play `sfx` first."""
    if action is None or sfx is None:
        return action
    wants_event = len(inspect.signature(action).parameters) > 0
    if inspect.iscoroutinefunction(action):
        async def handler_e(e):
            play(sfx)
            return await action(e)

        async def handler():
            play(sfx)
            return await action()

        return handler_e if wants_event else handler

    def handler_e(e):
        play(sfx)
        return action(e)

    def handler():
        play(sfx)
        return action()

    return handler_e if wants_event else handler


def styled_button(label, fill=None, on_click=None, visible=True, disabled=False,
                  width=BUTTON_WIDTH, icon=None, sfx="click"):
    """With `icon`, it shows only that icon."""
    if icon:
        content = ft.Icon(icon, size=BUTTON_ICON_SIZE)
    else:
        family, weight = font("title", bold=True)
        content = ft.Text(label, size=BUTTON_TEXT_SIZE, font_family=family, weight=weight)
    return ft.Button(
        content=content,
        width=width,
        height=BUTTON_HEIGHT,
        on_click=with_sfx(on_click, sfx),
        visible=visible,
        disabled=disabled,
        style=button_style(fill),
    )


def option_button(label, on_click, width, sfx="click"):
    family, weight = font("title", True)
    return ft.Button(
        content=ft.Text(label, size=18, font_family=family, weight=weight),
        width=width,
        height=BUTTON_HEIGHT,
        on_click=with_sfx(on_click, sfx),
        style=choice_style(),
    )


def ink_text(value, size, color=None, bold=False, role=None, **kwargs):
    """`role`: "title", "small" or "number"; by default it follows the size."""
    role = role or ("small" if size <= SMALL_TEXT_SIZE else "title")
    family, weight = font(role, bold)
    return ft.Text(value, size=size, weight=weight, font_family=family,
                   color=color or palette.text_primary, **kwargs)


def number_text(value, size, color=None, bold=True, **kwargs):
    return ink_text(value, size, color, bold, role="number", **kwargs)


def section_title(value):
    return ink_text(value, SECTION_SIZE)


def drop_shadow(depth=4, color=None):
    return ft.BoxShadow(blur_radius=0, offset=ft.Offset(0, depth), color=color or palette.shadow)


def highlight_gradient():
    return ft.LinearGradient(
        begin=ft.Alignment.TOP_LEFT, end=ft.Alignment.BOTTOM_RIGHT,
        colors=[palette.highlight_start, palette.highlight_end],
    )


def pressable(control, height, always=False):
    """The control sinks ~3px and its shadow shrinks while pressed: in Modern, or `always`."""
    if not (always or is_modern()):
        return control
    resting = control.shadow
    pressed = ft.BoxShadow(blur_radius=0, offset=ft.Offset(0, 1), color=resting.color)
    control.animate_offset = ft.Animation(PRESS_MS // 2)

    def redraw():
        try:
            control.update()
        except RuntimeError:  # the tap opened another screen: this one is gone
            pass

    action = control.on_click
    wants_event = action is not None and len(inspect.signature(action).parameters) > 0

    # Inside the click: a redraw on tap-down dropped the tap (two taps needed).
    async def click(e):
        page = e.control.page
        control.offset = ft.Offset(0, 3 / height)
        control.shadow = pressed
        redraw()
        await asyncio.sleep(PRESS_MS / 1000)
        control.offset = ft.Offset(0, 0)
        control.shadow = resting
        redraw()
        if action is not None:
            result = action(e) if wants_event else action()
            if inspect.isawaitable(result):
                await result
        page.update()

    control.on_click = click
    return control


def raised_button(label, on_click, fill=None, color=None, height=56, size=24, bold=False,
                  visible=True, radius=CORNER_RADIUS, shadow=True, shadow_color=None,
                  sfx="click"):
    modern = is_modern()
    button = ft.Container(
        content=ink_text(label, size, color or palette.on_primary, bold or modern),
        height=height,
        bgcolor=fill or palette.primary,
        border=None if modern else ft.Border.all(2, palette.border),
        border_radius=16 if modern else radius,
        shadow=drop_shadow(4, shadow_color or (palette.primary_shadow if modern else None))
        if shadow or modern else None,
        alignment=ft.Alignment.CENTER,
        on_click=with_sfx(on_click, sfx),
        ink=not modern,
        visible=visible,
    )
    return pressable(button, height)


def outline_button(label, on_click, icon=None, height=52, size=22, visible=True, sfx="click"):
    controls = [ink_text(label, size, bold=is_modern())]
    if icon:
        controls.insert(0, ft.Icon(icon, size=size, color=palette.text_primary))
    content = ft.Row(controls, spacing=8, alignment=ft.MainAxisAlignment.CENTER,
                     vertical_alignment=ft.CrossAxisAlignment.CENTER)
    action = with_sfx(on_click, sfx)
    if is_modern():
        return pressable(ft.Container(
            content=content, height=height, bgcolor=palette.surface, border_radius=16,
            shadow=drop_shadow(4), on_click=action, visible=visible,
        ), height)
    return ft.Container(
        content=content,
        height=height,
        border=ft.Border.all(2, palette.border),
        border_radius=CORNER_RADIUS,
        on_click=action,
        ink=True,
        visible=visible,
    )


def panel(content, fill=None, padding=18, radius=16, shadow_depth=4, border=True,
          gradient=False):
    if is_modern():
        return ft.Container(
            content=content,
            bgcolor=None if gradient else (fill or palette.surface),
            gradient=highlight_gradient() if gradient else None,
            border_radius=BIG_RADIUS,
            padding=padding,
            shadow=drop_shadow(6, palette.primary_shadow if gradient else None),
        )
    return ft.Container(
        content=content,
        bgcolor=fill or palette.surface,
        border=ft.Border.all(2, palette.border) if border else None,
        border_radius=radius,
        padding=padding,
        shadow=drop_shadow(shadow_depth) if shadow_depth else None,
    )


def chip_colors(selected):
    """(background, text) of a pill or card: picked or not."""
    if selected:
        return palette.primary, palette.on_primary
    if is_modern():
        return palette.surface, palette.text_primary
    return ft.Colors.with_opacity(CHIP_OPACITY, palette.surface), palette.text_primary


def chip(on_click, height=44, radius=999, expand=True, sfx="click"):
    action = with_sfx(on_click, sfx)
    if is_modern():
        return pressable(ft.Container(
            height=height, border_radius=radius if radius else 0, alignment=ft.Alignment.CENTER,
            shadow=drop_shadow(3), on_click=action, expand=expand,
        ), height or 44)
    return ft.Container(
        height=height,
        border=ft.Border.all(2, palette.border),
        border_radius=radius,
        alignment=ft.Alignment.CENTER,
        on_click=action,
        expand=expand,
    )


def segment(on_click, height=None, sfx="click"):
    """One item of a segmented selector (lives, Progress tabs)."""
    action = with_sfx(on_click, sfx)
    if is_modern():
        return ft.Container(border_radius=999, alignment=ft.Alignment.CENTER,
                            on_click=action, expand=True)
    return chip(action, height=height, radius=0, sfx=None)


def paint_segment(control, selected, classic_fill=None):
    """Colors one item; returns its text color. Classic keeps its own unpicked fill."""
    fill, color = chip_colors(selected)
    control.border = None
    if is_modern():
        control.bgcolor = fill if selected else None
    else:
        control.bgcolor = fill if selected else classic_fill
    return color


def segmented(items, height):
    if is_modern():
        return ft.Container(
            height=height, bgcolor=palette.track, border_radius=999, padding=4,
            content=ft.Row(items, spacing=4),
        )
    return ft.Container(
        height=height,
        border=ft.Border.all(2, palette.border),
        border_radius=999,
        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
        content=ft.Row(items, spacing=0),
    )


def top_icon_button(icon, on_click, tooltip=None, sfx="click"):
    """Progress, settings, back, close: a 42px square card in Modern."""
    action = with_sfx(on_click, sfx)
    if not is_modern():
        return ft.IconButton(icon, icon_color=palette.text_primary, icon_size=26,
                             tooltip=tooltip, on_click=action)
    return pressable(ft.Container(
        width=42, height=42, bgcolor=palette.surface, border_radius=14,
        shadow=drop_shadow(3), alignment=ft.Alignment.CENTER, tooltip=tooltip,
        content=ft.Icon(icon, size=22, color=palette.icon), on_click=action,
    ), 42)


def go_back(e):
    play("click")
    page = e.control.page
    page.navigate(page.views[-2].route)


class ChoiceButton(ft.Container):
    KEYS = "ABCD"

    def __init__(self, index, on_click):
        self.c_modern = is_modern()
        self.c_key = number_text(self.KEYS[index], 13, palette.on_primary)
        self.c_mark = ft.Icon(ft.Icons.CHECK, size=CHOICE_MARK_SIZE, color=palette.on_primary,
                              visible=False)
        self.c_badge = ft.Container(
            width=26, height=26, border_radius=999, alignment=ft.Alignment.CENTER,
            content=ft.Stack([self.c_key, self.c_mark], alignment=ft.Alignment.CENTER),
        )
        family, weight = font("title", self.c_modern)
        self.c_label = ft.Text("", size=CHOICE_TEXT_SIZE, color=palette.on_primary,
                               font_family=family, weight=weight,
                               max_lines=CHOICE_MAX_LINES, overflow=ft.TextOverflow.ELLIPSIS)
        self.c_flag = ft.Image(src="flags/br.png", fit=ft.BoxFit.CONTAIN, visible=False)
        self.c_main = ft.Container(content=ft.Stack([self.c_label, self.c_flag]), expand=True)
        self.c_hint_flag = ft.Image(src="flags/br.png", width=HINT_FLAG_WIDTH,
                                    height=HINT_FLAG_HEIGHT, fit=ft.BoxFit.CONTAIN, visible=False)
        self.c_hint_text = ink_text("", HINT_TEXT_SIZE, max_lines=1,
                                    overflow=ft.TextOverflow.ELLIPSIS, visible=False)
        self.c_body = ft.Container()
        self.c_badge_box = ft.Container(content=self.c_badge)
        super().__init__(
            content=ft.Stack([self.c_body, self.c_badge_box]),
            border=None if self.c_modern else ft.Border.all(2, palette.border),
            border_radius=18 if self.c_modern else CORNER_RADIUS,
            shadow=drop_shadow(4 if self.c_modern else 3),
            on_click=on_click,
            animate_scale=ft.Animation(PULSE_MS, ft.AnimationCurve.EASE_OUT),
            animate_offset=ft.Animation(SHAKE_MS, ft.AnimationCurve.EASE_IN_OUT),
            animate_opacity=ft.Animation(150),
        )
        self.paint()

    def show(self, grid, text=None, flag=None, hint_flag=False):
        """A name (`text`) or a flag (`flag`); `hint_flag` leaves room for reveal()'s flag."""
        self.c_hint_flag.visible = self.c_hint_text.visible = False
        self.c_label.visible = flag is None
        self.c_flag.visible = flag is not None
        if flag is None:
            self.c_label.value = text
        else:
            self.c_flag.src = flag
        if grid:
            self.width, self.height = HALF_BUTTON_WIDTH, GRID_CHOICE_HEIGHT
            self.c_body.left, self.c_body.right, self.c_body.top, self.c_body.bottom = 8, 8, 32, 8
            self.c_main.alignment = ft.Alignment.CENTER
            self.c_label.text_align = self.c_hint_text.text_align = ft.TextAlign.CENTER
            self.c_body.content = ft.Column(
                [self.c_main, self.c_hint_flag, self.c_hint_text], spacing=2,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            )
            self.c_label.max_lines = CHOICE_MAX_LINES
            self.c_label.size = fit_size(text or "", GRID_LABEL_WIDTH, CHOICE_MAX_LINES,
                                         GRID_CHOICE_SIZE, GRID_CHOICE_MIN_SIZE)
            self.c_badge_box.left, self.c_badge_box.top = 6, 6
        else:
            height = LIST_CHOICE_HEIGHT if flag is None else LIST_FLAG_CHOICE_HEIGHT
            self.width, self.height = CONTENT_WIDTH, height
            self.c_body.left, self.c_body.right, self.c_body.top, self.c_body.bottom = 52, 12, 6, 6
            self.c_main.alignment = ft.Alignment.CENTER_LEFT
            self.c_label.text_align = self.c_hint_text.text_align = ft.TextAlign.LEFT
            self.c_label.max_lines = LIST_CHOICE_LINES
            width = LIST_LABEL_WIDTH - (HINT_FLAG_WIDTH + HINT_GAP if hint_flag else 0)
            self.c_label.size = fit_size(text or "", width, LIST_CHOICE_LINES,
                                         CHOICE_TEXT_SIZE, CHOICE_MIN_SIZE)
            self.c_body.content = ft.Column([
                ft.Row([self.c_main, self.c_hint_flag], expand=True, spacing=HINT_GAP,
                       vertical_alignment=ft.CrossAxisAlignment.CENTER),
                self.c_hint_text,
            ], spacing=0)
            self.c_badge_box.left, self.c_badge_box.top = 14, (height - 4 - 26) / 2
        self.paint()

    def reveal(self, flag=None, text=None):
        """During the answer: the option's flag (`flag`, its src) or country name."""
        self.c_hint_flag.visible = flag is not None
        self.c_hint_text.visible = text is not None
        if flag is not None:
            self.c_hint_flag.src = flag
        if text is not None:
            self.c_hint_text.value = text
            self.c_hint_text.color = self.c_label.color

    def paint(self, fill=None, mark=None, faded=False):
        """`fill`: green or red after an answer. `mark`: ✓ or ✕ in place of the letter."""
        self.c_mark.visible = mark is not None
        self.c_key.visible = mark is None
        if mark is not None:
            self.c_mark.icon = mark
        if self.c_modern:
            answered = fill is not None
            self.bgcolor = fill or palette.surface
            ink = palette.on_primary if answered else palette.text_primary
            self.c_label.color = ink
            self.c_badge.bgcolor = (ft.Colors.with_opacity(0.25, palette.on_primary)
                                    if answered else palette.badge)
            self.c_key.color = self.c_mark.color = palette.on_primary if answered else palette.on_badge
            self.c_badge.border = None
        else:
            self.bgcolor = fill or palette.primary
            self.c_badge.border = ft.Border.all(1.5, ft.Colors.with_opacity(0.6, palette.on_primary))
        self.opacity = palette.faded if faded else 1
        self.scale = 1
        self.offset = ft.Offset(0, 0)


def flag_src(country):
    return f"flags/{country.code.lower()}.png"


def screen(route, controls, title=None, appbar=None, **kwargs):
    if title:
        modern = is_modern()
        appbar = ft.AppBar(
            title=ink_text(title, HEADER_SIZE, bold=modern),
            center_title=False,
            bgcolor=ft.Colors.TRANSPARENT,
            color=palette.text_primary,
            elevation=0,
            title_spacing=0 if not modern else 12,
            leading=ft.Container(top_icon_button(ft.Icons.ARROW_BACK, go_back, sfx=None),
                                 alignment=ft.Alignment.CENTER) if modern else None,
            leading_width=66 if modern else None,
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
