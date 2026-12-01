import flet as ft

from countries import DEFAULT_TIERS, REGION_NAMES, game_pool
from game import CHOICES_COUNT, starting_lives
from i18n import t
from rush import DEFAULT_DURATION, DURATIONS
from ui.settings import (
    DEFAULT_COUNT, FLAG_COUNT_OPTIONS, TIER_NAMES, GameSettings, region_label, tier_label,
)
from ui.sound import play as play_sound
from ui.theme import is_modern, palette
from ui.widgets import drop_shadow, go_back, ink_text, number_text, pressable, screen

REGIONS = [None, *REGION_NAMES]
CARD_FLAGS = {
    None: ("br", "jp"), "Africa": ("ke", "za"), "Americas": ("ca", "mx"),
    "Asia": ("kr", "cn"), "Europe": ("gb", "ch"), "Oceania": ("au", "pg"),
}
COUNT_WEIGHTS = {10: 20, 20: 20, 50: 20, None: 27}  # "All" gets 1.35 parts
SIDE = 20
GAP = 8
REGION_HEIGHT = 50
SEGMENTED_HEIGHT = 44
FLAG_W, FLAG_H, FLAG_OVERLAP = 28, 20, 7
FADE_HEIGHT = 28
DISABLED_OPACITY = 0.3


def card_border(width=2):
    return ft.Border.all(width, palette.card_border) if palette.card_border else None


def card(on_click, height, radius, depth, **kwargs):
    """A card with a solid shadow that sinks when pressed, in every style."""
    kwargs.setdefault("border", card_border())
    kwargs.setdefault("shadow", drop_shadow(depth))
    return pressable(ft.Container(height=height, border_radius=radius, on_click=on_click,
                                  **kwargs), height, always=True)


def label(value, size, color=None, role=None, **kwargs):
    return ink_text(value, size, color, bold=is_modern(), role=role, max_lines=1,
                    overflow=ft.TextOverflow.ELLIPSIS, **kwargs)


class SetupScreen:
    def __init__(self, mode, countries, store, on_start):
        self.mode = mode
        self.countries = countries
        self.store = store
        self.on_start = on_start
        self.noun = t(f"noun.{mode}")
        self.tiers = set(DEFAULT_TIERS)
        self.region = None
        self.unlimited_lives = False
        self.count = DEFAULT_COUNT
        self.rush_on = False  # Classic or Time Rush, kept while the app is open
        self.duration = DEFAULT_DURATION

        self.region_cards = {
            region: card(self._handler(self.pick_region, region), REGION_HEIGHT, 16, 3,
                         expand=True, padding=ft.Padding.symmetric(horizontal=10))
            for region in REGIONS
        }
        self.tier_buttons = {
            tier: ft.Container(height=44, border_radius=14, expand=True,
                               alignment=ft.Alignment.CENTER,
                               on_click=self._handler(self.toggle_tier, tier))
            for tier in TIER_NAMES
        }
        self.lives_items = {
            unlimited: self._segment(self._handler(self.pick_lives, unlimited), 1)
            for unlimited in (False, True)
        }
        self.count_items = {
            count: self._segment(self._handler(self.pick_count, count), COUNT_WEIGHTS[count])
            for count in FLAG_COUNT_OPTIONS
        }
        self.style_items = {
            rush: self._segment(self._handler(self.pick_style, rush), 1) for rush in (False, True)
        }
        self.duration_items = {
            seconds: self._segment(self._handler(self.pick_duration, seconds), 1)
            for seconds in DURATIONS
        }
        self.record = number_text("", 18, palette.text_primary)
        badge = ft.Container(
            bgcolor=palette.gold_soft, border=ft.Border.all(1.5, palette.trophy),
            border_radius=999, padding=ft.Padding.symmetric(horizontal=14, vertical=4),
            content=ft.Row([ft.Icon(ft.Icons.EMOJI_EVENTS, size=18, color=palette.trophy),
                            self.record], tight=True, spacing=6,
                           vertical_alignment=ft.CrossAxisAlignment.CENTER),
        )
        self.trophy = ft.Row([badge], alignment=ft.MainAxisAlignment.CENTER)
        self.play_text = label("", 20, palette.on_cta, role="title")
        self.play_button = card(
            self.play, 56, 16, 4, bgcolor=palette.cta, border=None,
            shadow=drop_shadow(4, palette.cta_shadow), alignment=ft.Alignment.CENTER,
            content=ft.Row(
                alignment=ft.MainAxisAlignment.CENTER, spacing=8,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[self.play_text,
                          ft.Icon(ft.Icons.ARROW_FORWARD, size=22, color=palette.on_cta)],
            ),
        )
        self.paint()

    # Factories, not `lambda v=value:`: Flet would pass the click event into v.
    def _handler(self, method, value):
        return lambda: method(value)

    def _segment(self, on_click, weight):
        return ft.Container(border_radius=10, expand=weight, alignment=ft.Alignment.CENTER,
                            on_click=on_click)

    def settings(self):
        if self.rush_on:
            return GameSettings(self.mode, frozenset(self.tiers), None, True, self.region,
                                rush=self.duration)
        return GameSettings(
            self.mode, frozenset(self.tiers), self.count, self.unlimited_lives, self.region
        )

    def pool_size(self, region):
        return len(game_pool(self.countries, self.tiers, region))

    def toggle_tier(self, tier):
        if tier in self.tiers:
            if len(self.tiers) == 1:
                return
            self.tiers.remove(tier)
        else:
            self.tiers.add(tier)
        play_sound("select")
        if self.pool_size(self.region) < CHOICES_COUNT:
            self.region = None
        self.paint()

    def pick_region(self, region):
        play_sound("click")
        self.region = region
        self.paint()

    def pick_lives(self, unlimited):
        play_sound("click")
        self.unlimited_lives = unlimited
        self.paint()

    def pick_count(self, count):
        play_sound("click")
        self.count = count
        self.paint()

    def pick_style(self, rush):
        play_sound("click")
        self.rush_on = rush
        self.paint()

    def pick_duration(self, seconds):
        play_sound("click")
        self.duration = seconds
        self.paint()

    def play(self):
        play_sound("bong")
        self.on_start(self.settings())

    def refresh_records(self):
        best = self.store.best(self.settings())
        self.trophy.visible = bool(best)
        self.record.value = str(best) if best else ""

    # --- painting ---------------------------------------------------------------------

    def paint(self):
        for region, control in self.region_cards.items():
            self._paint_region(region, control)
        for tier, control in self.tier_buttons.items():
            self._paint_tier(tier, control)
        size = self.pool_size(self.region)
        if self.count is not None and self.count >= size:
            self.count = None
        for unlimited, control in self.lives_items.items():
            self._paint_lives(unlimited, control)
        for count, control in self.count_items.items():
            self._paint_count(count, control, size)
        for rush, control in self.style_items.items():
            self._paint_style(rush, control)
        for seconds, control in self.duration_items.items():
            ink = self._paint_segment(control, seconds == self.duration)
            control.content = number_text(f"{seconds}s", 16, ink)
        if hasattr(self, "classic_blocks"):
            for block in self.classic_blocks:
                block.visible = not self.rush_on
            self.duration_block.visible = self.rush_on
        if self.rush_on:
            self.play_text.value = t("setup.play_rush", n=self.duration)
        else:
            played = self.count if self.count is not None else size
            self.play_text.value = t("setup.play", count=played, noun=self.noun)
        self.refresh_records()

    def _paint_style(self, rush, control):
        ink = self._paint_segment(control, rush == self.rush_on)
        icon = ft.Icons.TIMER if rush else ft.Icons.FLAG
        words = label(t("setup.rush" if rush else "setup.classic"), 15, ink, role="title")
        words.expand, words.expand_loose = True, True
        control.content = ft.Row(
            [ft.Icon(icon, size=18, color=ink), words], spacing=6,
            alignment=ft.MainAxisAlignment.CENTER, vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

    def _paint_region(self, region, control):
        size = self.pool_size(region)
        picked = region == self.region
        ink = palette.on_primary if picked else palette.text_primary
        muted = palette.on_primary if picked else palette.text_muted
        control.bgcolor = palette.primary if picked else palette.surface
        control.disabled = size < CHOICES_COUNT
        control.opacity = DISABLED_OPACITY if control.disabled else 1
        control.content = ft.Row(
            spacing=10, vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                self._flag_pair(region),
                ft.Column(spacing=0, expand=True, alignment=ft.MainAxisAlignment.CENTER, controls=[
                    label(region_label(region), 16, ink, role="title"),
                    label(t("setup.card_count", count=size, noun=self.noun), 12, muted,
                          role="small"),
                ]),
            ],
        )

    def _flag_pair(self, region):
        offset = FLAG_W - FLAG_OVERLAP
        return ft.Stack(
            width=FLAG_W + offset, height=FLAG_H,
            controls=[
                ft.Container(
                    left=i * offset, width=FLAG_W, height=FLAG_H, border_radius=4,
                    border=ft.Border.all(1, palette.surface),
                    clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
                    content=ft.Image(src=f"flags/{code}.png", fit=ft.BoxFit.COVER),
                )
                for i, code in enumerate(CARD_FLAGS[region])
            ],
        )

    def _paint_tier(self, tier, control):
        picked = tier in self.tiers
        dot_color = palette.difficulty[tier - 1]
        dot = ft.Container(
            width=18, height=18, border_radius=9, alignment=ft.Alignment.CENTER,
            bgcolor=dot_color if picked else None,
            border=None if picked else ft.Border.all(2, dot_color),
            content=ft.Icon(ft.Icons.CHECK, size=12, color=palette.on_primary) if picked else None,
        )
        control.bgcolor = palette.selection_soft if picked else None
        control.border = ft.Border.all(2, palette.primary if picked else palette.track)
        text = label(tier_label(tier), 15, palette.text_primary, role="title")
        text.expand, text.expand_loose = True, True
        control.content = ft.Row([dot, text], spacing=6, alignment=ft.MainAxisAlignment.CENTER,
                                 vertical_alignment=ft.CrossAxisAlignment.CENTER)

    def _paint_segment(self, control, picked):
        control.bgcolor = palette.primary if picked else None
        return palette.on_primary if picked else palette.text_primary

    def _paint_lives(self, unlimited, control):
        picked = unlimited == self.unlimited_lives
        ink = self._paint_segment(control, picked)
        if unlimited:
            icon, icon_color, text = ft.Icons.ALL_INCLUSIVE, ink, t("setup.no_limit")
        else:
            icon, icon_color = ft.Icons.FAVORITE, ink if picked else palette.heart
            text = t("setup.lives_count", count=starting_lives(self.count))
        words = label(text, 15, ink, role="title")
        words.expand, words.expand_loose = True, True
        control.content = ft.Row(
            [ft.Icon(icon, size=18, color=icon_color), words], spacing=6,
            alignment=ft.MainAxisAlignment.CENTER, vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

    def _paint_count(self, count, control, size):
        ink = self._paint_segment(control, count == self.count)
        control.disabled = count is not None and count >= size
        control.opacity = DISABLED_OPACITY if control.disabled else 1
        if count is None:
            control.content = ft.Column(
                spacing=0, alignment=ft.MainAxisAlignment.CENTER,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[label(t(f"count_all.{self.mode}"), 14, ink, role="title"),
                          number_text(str(size), 10, ink, bold=False)],
            )
        else:
            control.content = number_text(str(count), 16, ink)

    # --- layout -----------------------------------------------------------------------

    def _segmented(self, items):
        return ft.Container(
            height=SEGMENTED_HEIGHT, border_radius=14, padding=4, bgcolor=palette.track,
            content=ft.Row(list(items), spacing=4),
        )

    def _block(self, title, control, note=None):
        heading = [label(title, 15, palette.text_primary, role="title")]
        if note:
            heading.append(label(note, 12, palette.text_muted, role="small"))
        return ft.Column(spacing=8, controls=[
            ft.Row(heading, alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                   vertical_alignment=ft.CrossAxisAlignment.CENTER),
            control,
        ])

    def view(self):
        back = card(go_back, 42, 14, 3, width=42, bgcolor=palette.surface,
                    alignment=ft.Alignment.CENTER,
                    content=ft.Icon(ft.Icons.ARROW_BACK, size=22, color=palette.icon))
        header = ft.Row(
            spacing=14, vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[back, label(t(f"mode.{self.mode}"), 26, palette.text_primary,
                                  role="title", expand=True)],
        )
        regions = list(self.region_cards.values())
        self.classic_blocks = [
            self._block(t("setup.lives"), self._segmented(self.lives_items.values())),
            self._block(t(f"count_question.{self.mode}"),
                        self._segmented(self.count_items.values())),
        ]
        self.duration_block = self._block(t("setup.duration"),
                                          self._segmented(self.duration_items.values()),
                                          note=t("setup.rush_note"))
        self.paint()
        rules = ft.Container(
            bgcolor=palette.surface, border_radius=20, padding=12, border=card_border(),
            shadow=drop_shadow(4),
            content=ft.Column(spacing=12, controls=[
                self._block(t("setup.difficulty"),
                            ft.Row(list(self.tier_buttons.values()), spacing=GAP),
                            note=t("setup.pick_any")),
                *self.classic_blocks,
                self.duration_block,
            ]),
        )
        body = ft.Column(
            expand=True, spacing=10, scroll=ft.ScrollMode.AUTO,
            controls=[
                self._segmented(self.style_items.values()),
                ft.Container(height=4),
                label(t("setup.continent"), 17, palette.text_primary, role="title"),
                *[ft.Row(regions[i:i + 2], spacing=GAP) for i in range(0, len(regions), 2)],
                ft.Container(height=6),
                label(t("setup.rules"), 17, palette.text_primary, role="title"),
                rules,
                ft.Container(height=FADE_HEIGHT),
            ],
        )
        # Only the alpha matters: the list fades into the real background, no strip.
        ink = palette.text_primary
        faded_body = ft.ShaderMask(
            content=body, blend_mode=ft.BlendMode.DST_IN, expand=True,
            shader=ft.LinearGradient(
                begin=ft.Alignment.TOP_CENTER, end=ft.Alignment.BOTTOM_CENTER,
                colors=[ink, ink, ft.Colors.with_opacity(0, ink)], stops=[0, 0.93, 1],
            ),
        )
        footer = ft.Container(
            padding=ft.Padding.only(top=4, bottom=12),
            content=ft.Column(spacing=10, controls=[self.trophy, self.play_button]),
        )
        return screen(
            f"/{self.mode}",
            [ft.SafeArea(expand=True, content=ft.Container(
                expand=True, padding=ft.Padding.symmetric(horizontal=SIDE),
                content=ft.Column(expand=True, spacing=12, controls=[
                    ft.Container(header, padding=ft.Padding.only(top=8)),
                    faded_body,
                    footer,
                ]),
            ))],
            padding=0,
        )
