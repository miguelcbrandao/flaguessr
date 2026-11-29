import flet as ft

from countries import DEFAULT_TIERS, REGION_NAMES, game_pool
from game import CHOICES_COUNT
from i18n import t
from ui.settings import (
    DEFAULT_COUNT, FLAG_COUNT_OPTIONS, TIER_NAMES, GameSettings, region_label, tier_label,
)
from ui.theme import GAP, HINT_SIZE, NUMBER_FONT, palette
from ui.widgets import (
    chip, chip_colors, ink_text, number_text, raised_button, screen, section_title,
)

REGIONS = [None, *REGION_NAMES]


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

        self.tier_chips = {tier: chip(self._handler(self.toggle_tier, tier)) for tier in TIER_NAMES}
        self.region_cards = {
            region: chip(self._handler(self.pick_region, region), height=54, radius=12)
            for region in REGIONS
        }
        self.lives_chips = {
            unlimited: chip(self._handler(self.pick_lives, unlimited), radius=0)
            for unlimited in (False, True)
        }
        self.count_chips = {
            count: chip(self._handler(self.pick_count, count), radius=12)
            for count in FLAG_COUNT_OPTIONS
        }
        self.summary = ink_text("", HINT_SIZE, font_family=NUMBER_FONT)
        self.record = number_text("", HINT_SIZE, bold=False)
        self.trophy = ft.Row(
            spacing=3, vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[ft.Icon(ft.Icons.EMOJI_EVENTS, size=16, color=palette.text_primary),
                      self.record],
        )
        self.paint()

    # Factories, not `lambda v=value:`: Flet would pass the click event into v.
    def _handler(self, method, value):
        return lambda: method(value)

    def settings(self):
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
        if self.pool_size(self.region) < CHOICES_COUNT:
            self.region = None
        self.paint()

    def pick_region(self, region):
        self.region = region
        self.paint()

    def pick_lives(self, unlimited):
        self.unlimited_lives = unlimited
        self.paint()

    def pick_count(self, count):
        self.count = count
        self.paint()

    def play(self):
        self.on_start(self.settings())

    def refresh_records(self):
        best = self.store.best(self.settings())
        self.trophy.visible = bool(best)
        self.record.value = str(best) if best else ""

    def paint(self):
        for tier, control in self.tier_chips.items():
            picked = tier in self.tiers
            fill, color = chip_colors(picked)
            control.bgcolor = fill
            control.content = ft.Row(
                spacing=4, alignment=ft.MainAxisAlignment.CENTER,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[ft.Icon(ft.Icons.CHECK, size=16, color=color, visible=picked),
                          ink_text(tier_label(tier), 18, color)],
            )
        for region, card in self.region_cards.items():
            size = self.pool_size(region)
            fill, color = chip_colors(region == self.region)
            card.bgcolor = fill
            card.disabled = size < CHOICES_COUNT
            card.opacity = palette.faded if card.disabled else 1
            card.content = ft.Column(
                spacing=0, alignment=ft.MainAxisAlignment.CENTER,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[ink_text(region_label(region), 18, color),
                          number_text(t("setup.card_count", count=size, noun=self.noun), 12,
                                      color, bold=False)],
            )
        for unlimited, control in self.lives_chips.items():
            picked = unlimited == self.unlimited_lives
            fill, color = chip_colors(picked)
            control.bgcolor = fill
            control.border = None
            icon = ft.Icons.ALL_INCLUSIVE if unlimited else ft.Icons.FAVORITE
            if not unlimited:
                color = palette.heart
            control.content = ft.Icon(icon, size=24, color=color)
        size = self.pool_size(self.region)
        if self.count is not None and self.count >= size:
            self.count = None
        for count, control in self.count_chips.items():
            fill, color = chip_colors(count == self.count)
            control.bgcolor = fill
            control.disabled = count is not None and count >= size
            control.opacity = palette.faded if control.disabled else 1
            label = t(f"count_all.{self.mode}") if count is None else str(count)
            control.content = number_text(label, 17, color)
        tiers = " · ".join(tier_label(tier) for tier in sorted(self.tiers))
        self.summary.value = f"{tiers} — {region_label(self.region)}"
        self.refresh_records()

    def view(self):
        regions = list(self.region_cards.values())
        lives = ft.Container(
            height=44,
            border=ft.Border.all(2, palette.border),
            border_radius=999,
            clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
            content=ft.Row(list(self.lives_chips.values()), spacing=0),
        )
        body = ft.Column(
            expand=True,
            spacing=10,
            scroll=ft.ScrollMode.AUTO,
            controls=[
                section_title(t("setup.difficulty")),
                ft.Row(list(self.tier_chips.values()), spacing=8),
                ft.Container(height=8),
                section_title(t("setup.continent")),
                *[ft.Row(regions[i:i + 2], spacing=8) for i in range(0, len(regions), 2)],
                ft.Container(height=8),
                section_title(t("setup.lives")),
                lives,
                ft.Container(height=8),
                section_title(t(f"count_question.{self.mode}")),
                ft.Row(list(self.count_chips.values()), spacing=8),
            ],
        )
        footer = ft.Column(
            spacing=10,
            controls=[
                ft.Row([self.summary, self.trophy],
                       alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                raised_button(t("setup.play"), self.play, height=58, size=26),
            ],
        )
        return screen(
            f"/{self.mode}",
            [ft.Container(width=332, expand=True,
                          padding=ft.Padding.only(bottom=26),
                          content=ft.Column([body, footer], expand=True, spacing=GAP))],
            title=t(f"mode.{self.mode}"),
        )
