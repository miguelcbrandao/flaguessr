import flet as ft

from ui.theme import (
    BUTTON_HEIGHT, BUTTON_ICON_SIZE, BUTTON_TEXT_SIZE, BUTTON_WIDTH, CHIP_OPACITY,
    CHOICE_MARK_SIZE, CHOICE_MAX_LINES, CHOICE_TEXT_SIZE, CONTENT_WIDTH, CORNER_RADIUS,
    GRID_CHOICE_HEIGHT, HALF_BUTTON_WIDTH, HEADER_SIZE, LIST_CHOICE_HEIGHT,
    LIST_FLAG_CHOICE_HEIGHT, NUMBER_FONT, PULSE_MS, SECTION_SIZE, SHAKE_MS, button_style,
    choice_style, palette, paper,
)


def styled_button(label, fill=None, on_click=None, visible=True, disabled=False,
                  width=BUTTON_WIDTH, icon=None):
    """With `icon`, it shows only that icon."""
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


def option_button(label, on_click, width):
    return ft.Button(
        content=ft.Text(label, size=18, weight=ft.FontWeight.BOLD),
        width=width,
        height=BUTTON_HEIGHT,
        on_click=on_click,
        style=choice_style(),
    )


def ink_text(value, size, color=None, bold=False, **kwargs):
    color = color or palette.text_primary
    weight = ft.FontWeight.BOLD if bold else ft.FontWeight.NORMAL
    return ft.Text(value, size=size, weight=weight, color=color, **kwargs)


def number_text(value, size, color=None, bold=True, **kwargs):
    return ink_text(value, size, color, bold, font_family=NUMBER_FONT, **kwargs)


def section_title(value):
    return ink_text(value, SECTION_SIZE)


def drop_shadow(depth=4):
    return ft.BoxShadow(blur_radius=0, offset=ft.Offset(0, depth), color=palette.shadow)


def raised_button(label, on_click, fill=None, color=None, height=56, size=24, bold=False,
                  visible=True, radius=CORNER_RADIUS, shadow=True):
    return ft.Container(
        content=ink_text(label, size, color or palette.on_primary, bold),
        height=height,
        bgcolor=fill or palette.primary,
        border=ft.Border.all(2, palette.border),
        border_radius=radius,
        shadow=drop_shadow() if shadow else None,
        alignment=ft.Alignment.CENTER,
        on_click=on_click,
        ink=True,
        visible=visible,
    )


def outline_button(label, on_click, icon=None, height=52, size=22, visible=True):
    controls = [ink_text(label, size)]
    if icon:
        controls.insert(0, ft.Icon(icon, size=size, color=palette.text_primary))
    return ft.Container(
        content=ft.Row(controls, spacing=8, alignment=ft.MainAxisAlignment.CENTER,
                       vertical_alignment=ft.CrossAxisAlignment.CENTER),
        height=height,
        border=ft.Border.all(2, palette.border),
        border_radius=CORNER_RADIUS,
        on_click=on_click,
        ink=True,
        visible=visible,
    )


def panel(content, fill=None, padding=18, radius=16, shadow_depth=4, border=True):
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
    return ft.Colors.with_opacity(CHIP_OPACITY, palette.surface), palette.text_primary


def chip(on_click, height=44, radius=999, expand=True):
    return ft.Container(
        height=height,
        border=ft.Border.all(2, palette.border),
        border_radius=radius,
        alignment=ft.Alignment.CENTER,
        on_click=on_click,
        expand=expand,
    )


class ChoiceButton(ft.Container):
    KEYS = "ABCD"

    def __init__(self, index, on_click):
        self.c_key = ft.Text(self.KEYS[index], size=13, weight=ft.FontWeight.BOLD,
                           font_family=NUMBER_FONT, color=palette.on_primary)
        self.c_mark = ft.Icon(ft.Icons.CHECK, size=CHOICE_MARK_SIZE, color=palette.on_primary,
                            visible=False)
        self.c_badge = ft.Container(
            width=26, height=26, border_radius=999, alignment=ft.Alignment.CENTER,
            border=ft.Border.all(1.5, ft.Colors.with_opacity(0.6, palette.on_primary)),
            content=ft.Stack([self.c_key, self.c_mark], alignment=ft.Alignment.CENTER),
        )
        self.c_label = ft.Text("", size=CHOICE_TEXT_SIZE, color=palette.on_primary,
                             max_lines=CHOICE_MAX_LINES, overflow=ft.TextOverflow.ELLIPSIS)
        self.c_flag = ft.Image(src="flags/br.png", fit=ft.BoxFit.CONTAIN, visible=False)
        self.c_body = ft.Container(content=ft.Stack([self.c_label, self.c_flag]))
        self.c_badge_box = ft.Container(content=self.c_badge)
        super().__init__(
            content=ft.Stack([self.c_body, self.c_badge_box]),
            border=ft.Border.all(2, palette.border),
            border_radius=CORNER_RADIUS,
            shadow=drop_shadow(3),
            on_click=on_click,
            animate_scale=ft.Animation(PULSE_MS, ft.AnimationCurve.EASE_OUT),
            animate_offset=ft.Animation(SHAKE_MS, ft.AnimationCurve.EASE_IN_OUT),
            animate_opacity=ft.Animation(150),
        )
        self.paint()

    def show(self, grid, text=None, flag=None):
        """A name (`text`) or, in Flag Match, a flag image (`flag`, its src)."""
        self.c_label.visible = flag is None
        self.c_flag.visible = flag is not None
        if flag is None:
            self.c_label.value = text
        else:
            self.c_flag.src = flag
        if grid:
            self.width, self.height = HALF_BUTTON_WIDTH, GRID_CHOICE_HEIGHT
            self.c_body.left, self.c_body.right, self.c_body.top, self.c_body.bottom = 8, 8, 32, 8
            self.c_body.alignment = ft.Alignment.CENTER
            self.c_label.text_align = ft.TextAlign.CENTER
            self.c_label.size = 18
            self.c_badge_box.left, self.c_badge_box.top = 6, 6
        else:
            height = LIST_CHOICE_HEIGHT if flag is None else LIST_FLAG_CHOICE_HEIGHT
            self.width, self.height = CONTENT_WIDTH, height
            self.c_body.left, self.c_body.right, self.c_body.top, self.c_body.bottom = 52, 12, 6, 6
            self.c_body.alignment = ft.Alignment.CENTER_LEFT
            self.c_label.text_align = ft.TextAlign.LEFT
            self.c_label.size = CHOICE_TEXT_SIZE
            self.c_badge_box.left, self.c_badge_box.top = 14, (height - 4 - 26) / 2
        self.paint()

    def paint(self, fill=None, mark=None, faded=False):
        """`mark`: ft.Icons.CHECK or CLOSE in place of the letter (colorblind mode)."""
        self.bgcolor = fill or palette.primary
        self.c_mark.visible = mark is not None
        self.c_key.visible = mark is None
        if mark is not None:
            self.c_mark.icon = mark
        self.opacity = palette.faded if faded else 1
        self.scale = 1
        self.offset = ft.Offset(0, 0)


def flag_src(country):
    return f"flags/{country.code.lower()}.png"


def screen(route, controls, title=None, appbar=None, **kwargs):
    if title:
        appbar = ft.AppBar(
            title=ink_text(title, HEADER_SIZE),
            center_title=False,
            bgcolor=ft.Colors.TRANSPARENT,
            color=palette.text_primary,
            elevation=0,
            title_spacing=0,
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
