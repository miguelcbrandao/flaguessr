"""A mode's setup, in up to three pages:

1. "/<mode>":         the difficulties to tick, and how to play: Quick, Full or Custom.
                      Quick and Full start the game right away (with lives).
2. "/<mode>/custom":  Custom only: the same difficulty buttons again (changing them
                      here updates the cards), and a continent or the whole World.
                      Each card shows how many countries the ticked difficulties leave.
3. "/<mode>/options": Custom only: lives or no lives, and how many flags.
"""

import flet as ft

from countries import REGION_NAMES, TIERS, DEFAULT_TIERS, game_pool
from game import CHOICES_COUNT
from i18n import t
from ui.settings import (
    FLAG_COUNT_OPTIONS, QUICK_COUNT, TIER_NAMES, GameSettings, region_label, tier_label,
)
from ui.theme import (
    BUTTON_TEXT_SIZE, CARD_HEIGHT, COUNT_BUTTON_WIDTH, GAP, HALF_BUTTON_WIDTH,
    HINT_SIZE, LABEL_SIZE, NUMBER_FONT, RECORD_LABEL_SPACING, RECORD_LABEL_WIDTH,
    SETUP_GAP, SUBTITLE_SIZE, THIRD_BUTTON_WIDTH, TROPHY_SIZE, button_style, palette,
)
from ui.widgets import ink_text, option_button, screen, styled_button


class SetupScreen:
    """One per mode. Its buttons are created once and kept, so the screen remembers
    the player's choices and can restyle them when one changes.

    `countries` are the ones this mode can ask about (Capitals: only those with a
    capital); the continent cards count from them. on_start(settings) starts a game.
    Its texts come from i18n.t, by mode ("mode.flags", "noun.capitals", ...)."""

    def __init__(self, mode, countries, store, navigate, on_start, on_home):
        self.mode = mode
        self.title = t(f"mode.{mode}")
        self.noun = t(f"noun.{mode}")  # on the cards: "53 flags", "53 countries"
        self.count_question = t(f"count_question.{mode}")
        self.countries = countries
        self.store = store
        self.navigate = navigate
        self.on_start = on_start
        self.on_home = on_home
        self.tiers = set(DEFAULT_TIERS)
        self.region = None  # Custom's continent, or None for the World
        self.unlimited_lives = False
        # True when the game on screen came from Custom: then the back gesture
        # returns through Custom's pages, not straight to page 1.
        self.custom = False

        # Page 1: difficulties, then the three ways to play.
        self.tier_buttons = self._tier_row_buttons()

        # Page 2: the difficulties again, then one card per continent plus World.
        # A control can only be on one screen, and both pages are in the stack at
        # once, so page 2 has its own copy; _paint_tiers keeps both alike.
        self.custom_tier_buttons = self._tier_row_buttons()
        self.cards = {}  # region (None = World) -> its button
        self.card_counts = {}  # region -> the "53 flags" text on its card
        for region in [*REGION_NAMES, None]:
            self.cards[region] = self._card(region)

        # Page 3.
        self.summary_text = ink_text("", LABEL_SIZE)  # "Europe · Easy + Medium"
        self.lives_button = styled_button(
            "", on_click=self._lives_handler(False), width=HALF_BUTTON_WIDTH,
            icon=ft.Icons.FAVORITE,
        )
        self.lives_button.content.color = palette.heart
        self.no_lives_button = styled_button(
            "", on_click=self._lives_handler(True), width=HALF_BUTTON_WIDTH,
            icon=ft.Icons.ALL_INCLUSIVE,
        )
        self.record_labels = {}  # flag count -> the "🏆 180" label beside its button
        # flag count -> its row. Counts that aren't below the chosen pool's size are
        # hidden (see _show_counts), so "All" is always the last and largest.
        self.count_rows = {count: self._count_row(count) for count in FLAG_COUNT_OPTIONS}

        self._paint_tiers()
        self.pick_lives(False)

    def _tier_row_buttons(self):
        return {
            tier: option_button(tier_label(tier), self._tier_handler(tier), THIRD_BUTTON_WIDTH)
            for tier in TIER_NAMES
        }

    def _tier_row(self, buttons):
        return ft.Row(
            controls=list(buttons.values()), spacing=GAP, alignment=ft.MainAxisAlignment.CENTER
        )

    # Handlers are made by these small factories so each takes no arguments.
    # (A `lambda n=number: ...` would not work: Flet sees one parameter and passes
    # the click event into it.)
    def _tier_handler(self, tier):
        return lambda: self.toggle_tier(tier)

    def _region_handler(self, region):
        return lambda: self.pick_region(region)

    def _lives_handler(self, unlimited):
        return lambda: self.pick_lives(unlimited)

    def _start_handler(self, count):
        return lambda: self.on_start(self.settings(count))

    def settings(self, count):
        """The Custom game the player gets by tapping `count` with the current choices."""
        return GameSettings(
            self.mode, frozenset(self.tiers), count, self.unlimited_lives, self.region
        )

    # --- page 1 -------------------------------------------------------------------------

    def toggle_tier(self, tier):
        if tier in self.tiers:
            if len(self.tiers) == 1:
                return  # at least one difficulty stays ticked
            self.tiers.remove(tier)
        else:
            self.tiers.add(tier)
        self._paint_tiers()

    def _paint_tiers(self):
        for buttons in (self.tier_buttons, self.custom_tier_buttons):
            for tier, button in buttons.items():
                button.opacity = 1 if tier in self.tiers else palette.faded
        # The continent cards count only the ticked difficulties.
        for region, button in self.cards.items():
            size = len(game_pool(self.countries, self.tiers, region))
            self.card_counts[region].value = t("setup.card_count", count=size, noun=self.noun)
            # A game needs CHOICES_COUNT countries to fill the four options.
            button.disabled = size < CHOICES_COUNT

    def play_quick(self):
        self.custom = False
        self.on_start(GameSettings(self.mode, frozenset(self.tiers), QUICK_COUNT, False))

    def play_full(self):
        self.custom = False
        self.on_start(GameSettings(self.mode, frozenset(self.tiers), None, False))

    def open_custom(self):
        self.custom = True
        self.navigate(f"/{self.mode}/custom")

    # --- page 2 -------------------------------------------------------------------------

    def _card(self, region):
        count = ft.Text("", size=HINT_SIZE, font_family=NUMBER_FONT)
        self.card_counts[region] = count
        return ft.Button(
            content=ft.Column(
                spacing=2,
                alignment=ft.MainAxisAlignment.CENTER,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Text(region_label(region), size=BUTTON_TEXT_SIZE,
                            weight=ft.FontWeight.BOLD),
                    count,
                ],
            ),
            width=HALF_BUTTON_WIDTH,
            height=CARD_HEIGHT,
            on_click=self._region_handler(region),
            style=button_style(palette.elevated if region is None else None),  # World stands out
        )

    def pick_region(self, region):
        self.region = region
        self.summary_text.value = self.settings(None).label
        self._show_counts()
        self.refresh_records()
        self.navigate(f"/{self.mode}/options")

    # --- page 3 -------------------------------------------------------------------------

    def _show_counts(self):
        # Only counts smaller than the chosen countries: with 28 in Europe, "50" and
        # "100" would just be "All" again. "All" is always shown.
        size = len(game_pool(self.countries, self.tiers, self.region))
        for count, row in self.count_rows.items():
            row.visible = count is None or count < size

    def pick_lives(self, unlimited):
        self.unlimited_lives = unlimited
        self.lives_button.opacity = palette.faded if unlimited else 1
        self.no_lives_button.opacity = 1 if unlimited else palette.faded
        self.refresh_records()

    def refresh_records(self):
        """Show, beside each count button, the record for the choices now selected."""
        for count, label in self.record_labels.items():
            best = self.store.best(self.settings(count))
            label.visible = bool(best)
            label.controls[1].value = str(best) if best else ""

    def _count_row(self, count):
        # The "25" button with its record in a label beside it ("🏆 180"). An empty
        # space of the same width on the other side keeps the button centered.
        button = styled_button(
            t(f"count_all.{self.mode}") if count is None else str(count),
            on_click=self._start_handler(count),
            width=COUNT_BUTTON_WIDTH,
        )
        label = ft.Row(
            spacing=4,
            visible=False,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Icon(ft.Icons.EMOJI_EVENTS, size=TROPHY_SIZE, color=palette.text_primary),
                ink_text("", TROPHY_SIZE, font_family=NUMBER_FONT),
            ],
        )
        self.record_labels[count] = label
        return ft.Row(
            alignment=ft.MainAxisAlignment.CENTER,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=RECORD_LABEL_SPACING,
            controls=[
                ft.Container(width=RECORD_LABEL_WIDTH),  # balances the label on the right
                button,
                # The label keeps its width even when hidden, so buttons never shift.
                ft.Container(width=RECORD_LABEL_WIDTH, content=label),
            ],
        )

    # --- the three pages ----------------------------------------------------------------

    def _way_to_play(self, label, hint, on_click):
        # A big button with one line under it saying what it does.
        return ft.Column(
            spacing=4,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[styled_button(label, on_click=on_click), ink_text(hint, HINT_SIZE)],
        )

    def view(self):
        """Page 1: which difficulties, and how to play."""
        return screen(
            f"/{self.mode}",
            [
                ink_text(t("setup.difficulty"), SUBTITLE_SIZE),
                self._tier_row(self.tier_buttons),
                ink_text(t("setup.how_to_play"), SUBTITLE_SIZE),
                self._way_to_play(
                    t("setup.quick"), t("setup.quick_hint", count=QUICK_COUNT, noun=self.noun),
                    self.play_quick,
                ),
                self._way_to_play(
                    t("setup.full"), t(f"setup.full_hint.{self.mode}"), self.play_full
                ),
                self._way_to_play(t("setup.custom"), t("setup.custom_hint"), self.open_custom),
            ],
            title=self.title,
            on_home=self.on_home,
            vertical_alignment=ft.MainAxisAlignment.CENTER,
            spacing=SETUP_GAP,
        )

    def custom_view(self):
        """Page 2 (Custom): which continent."""
        cards = list(self.cards.values())
        return screen(
            f"/{self.mode}/custom",
            [
                ink_text(t("setup.difficulty"), SUBTITLE_SIZE),
                self._tier_row(self.custom_tier_buttons),
                ink_text(t("setup.continent"), SUBTITLE_SIZE),
                *[
                    ft.Row(controls=cards[i:i + 2], spacing=GAP,
                           alignment=ft.MainAxisAlignment.CENTER)
                    for i in range(0, len(cards), 2)
                ],
            ],
            title=self.title,
            on_home=self.on_home,
            vertical_alignment=ft.MainAxisAlignment.CENTER,
            spacing=SETUP_GAP,
        )

    def options_view(self):
        """Page 3 (Custom): how to play, and how many."""
        return screen(
            f"/{self.mode}/options",
            [
                self.summary_text,
                ink_text(t("setup.lives"), SUBTITLE_SIZE),
                ft.Row(
                    controls=[self.lives_button, self.no_lives_button],
                    spacing=GAP,
                    alignment=ft.MainAxisAlignment.CENTER,
                ),
                ink_text(self.count_question, SUBTITLE_SIZE),
                *self.count_rows.values(),
            ],
            title=self.title,
            on_home=self.on_home,
            vertical_alignment=ft.MainAxisAlignment.CENTER,
            spacing=SETUP_GAP,
        )
