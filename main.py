"""Flaguessr: starts the app and moves between screens.

Routes: "/" home, "/settings", "/progress", "/<mode>" a mode's setup (difficulties,
and Quick / Full / Custom), "/<mode>/custom" Custom's continent, "/<mode>/options"
Custom's lives and count, "/<mode>/game" its game, "/<mode>/review" the end-of-game
mistakes review.
Each screen lives in its own module under ui/.
"""

import asyncio

import flet as ft

from countries import load_countries, with_capitals
from ui.game_screen import GameScreen
from ui.home_screen import HomeScreen
from ui.preferences import PreferenceStore
from ui.progress_screen import ProgressScreen
from ui.progress_store import ProgressStore
from ui.record_store import RecordStore
from ui.review_screen import ReviewScreen
from ui.settings_screen import SettingsScreen
from ui.setup_screen import SetupScreen
from ui.theme import MAIN_FONT, MAIN_FONT_FILE


async def main(page: ft.Page):
    page.fonts = {MAIN_FONT: MAIN_FONT_FILE}
    page.theme = ft.Theme(font_family=MAIN_FONT)

    countries = load_countries()
    # Capitals mode only asks about countries that have a capital.
    pools = {"flags": countries, "capitals": with_capitals(countries)}
    store = RecordStore()
    progress = ProgressStore()
    preferences = PreferenceStore()

    def go_home():
        page.navigate("/")

    def start_game(settings):
        game_screen.start(settings)
        page.navigate(f"/{settings.mode}/game")

    home = HomeScreen(page.navigate)
    setups = {
        mode: SetupScreen(
            mode, title, noun, question, pools[mode], store, page.navigate, start_game,
            go_home,
        )
        for mode, title, noun, question in [
            ("flags", "Flags", "flags", "How many flags?"),
            ("capitals", "Capitals", "countries", "How many countries?"),
        ]
    }
    def open_review():
        page.navigate(f"/{game_screen.settings.mode}/review")

    game_screen = GameScreen(
        page, pools["flags"], pools["capitals"], store, progress, preferences, go_home,
        open_review,
    )
    review_screen = ReviewScreen(go_home)
    progress_screen = ProgressScreen(progress, pools, go_home)

    def refresh_all_records():
        for setup in setups.values():
            setup.refresh_records()

    settings_screen = SettingsScreen(
        page, preferences, store, progress, refresh_all_records, go_home
    )

    game_routes = {f"/{mode}/game" for mode in setups}
    review_routes = {f"/{mode}/review" for mode in setups}
    shown_route = "/"  # the route on screen before this change

    async def route_change():
        nonlocal shown_route
        # Leaving a game in the middle (home or back) still counts for the record.
        # (Opening the review is only possible after the game ended and was recorded.)
        if shown_route in game_routes and page.route not in game_routes | review_routes:
            await game_screen.record()
            setups[game_screen.settings.mode].refresh_records()
        shown_route = page.route

        # Rebuild the stack of screens to match the route: home at the bottom, then
        # the mode's setup page, Custom's two pages (only if the game came from
        # Custom), then its game and review. Back gestures pop them in that order.
        page.views.clear()
        page.views.append(home.view())
        if page.route == "/settings":
            page.views.append(settings_screen.view())
        if page.route == "/progress":
            page.views.append(progress_screen.view())
        for mode, setup in setups.items():
            if not page.route.startswith(f"/{mode}"):
                continue
            page.views.append(setup.view())
            in_game = page.route in (f"/{mode}/game", f"/{mode}/review")
            through_custom = in_game and setup.custom
            if page.route in (f"/{mode}/custom", f"/{mode}/options") or through_custom:
                page.views.append(setup.custom_view())
            if page.route == f"/{mode}/options" or through_custom:
                page.views.append(setup.options_view())
        if page.route in game_routes | review_routes:
            mode = game_screen.settings.mode
            page.views.append(game_screen.view(f"/{mode}/game"))
        if page.route in review_routes:
            page.views.append(review_screen.view(page.route, game_screen.game, "Mistakes"))
        page.update()

    def view_pop(e):
        # Runs on the back arrow / Android back gesture.
        page.views.remove(e.view)
        page.navigate(page.views[-1].route)

    page.on_route_change = route_change
    page.on_view_pop = view_pop
    await route_change()

    async def load_saved():
        await asyncio.gather(store.load(), progress.load(), preferences.load())
        refresh_all_records()
        settings_screen.refresh()

    # Both at once: the home fades in on time even when there are many records.
    await asyncio.gather(home.fade_in(page), load_saved())


ft.run(main, assets_dir="assets")
