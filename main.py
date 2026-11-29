"""Flaguessr: starts the app and moves between screens.

Routes: "/" home, "/settings", "/<mode>" a mode's setup (which countries),
"/<mode>/options" its second setup page (lives, how many), "/<mode>/game" its game,
"/<mode>/review" the end-of-game mistakes review.
Each screen lives in its own module under ui/.
"""

import asyncio

import flet as ft

from countries import load_countries, with_capitals
from ui.game_screen import GameScreen
from ui.home_screen import HomeScreen
from ui.preferences import PreferenceStore
from ui.record_store import RecordStore
from ui.review_screen import ReviewScreen
from ui.settings_screen import SettingsScreen
from ui.setup_screen import SetupScreen
from ui.theme import MAIN_FONT, MAIN_FONT_FILE


async def main(page: ft.Page):
    page.fonts = {MAIN_FONT: MAIN_FONT_FILE}
    page.theme = ft.Theme(font_family=MAIN_FONT)

    countries = load_countries()
    store = RecordStore()
    preferences = PreferenceStore()

    def go_home():
        page.navigate("/")

    def start_game(settings):
        game_screen.start(settings)
        page.navigate(f"/{settings.mode}/game")

    def options_opener(mode):
        # Zero-argument: what page 1 of a mode's setup calls to open page 2.
        return lambda: page.navigate(f"/{mode}/options")

    home = HomeScreen(page.navigate)
    setups = {
        mode: SetupScreen(
            mode, title, question, store, options_opener(mode), start_game, go_home
        )
        for mode, title, question in [
            ("flags", "Flags", "How many flags?"),
            ("capitals", "Capitals", "How many countries?"),
        ]
    }
    def open_review():
        page.navigate(f"/{game_screen.settings.mode}/review")

    # Capitals mode only asks about countries that have a capital.
    game_screen = GameScreen(
        page, countries, with_capitals(countries), store, preferences, go_home, open_review
    )
    review_screen = ReviewScreen(go_home)

    def refresh_all_records():
        for setup in setups.values():
            setup.refresh_records()

    settings_screen = SettingsScreen(page, preferences, store, refresh_all_records, go_home)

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
        # the mode's two setup pages, then its game and review. Back gestures pop
        # them in that order.
        page.views.clear()
        page.views.append(home.view())
        if page.route == "/settings":
            page.views.append(settings_screen.view())
        for mode, setup in setups.items():
            if page.route.startswith(f"/{mode}"):
                page.views.append(setup.view())
            if page.route in (f"/{mode}/options", f"/{mode}/game", f"/{mode}/review"):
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
        await store.load()
        await preferences.load()
        refresh_all_records()
        settings_screen.refresh()

    # Both at once: the home fades in on time even when there are many records.
    await asyncio.gather(home.fade_in(page), load_saved())


ft.run(main, assets_dir="assets")
