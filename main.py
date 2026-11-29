"""Flaguessr: starts the app and moves between screens.

Routes: "/" home, "/settings", "/progress", "/<mode>" a mode's setup (difficulties,
and Quick / Full / Custom), "/<mode>/custom" Custom's continent, "/<mode>/options"
Custom's lives and count, "/<mode>/game" its game, "/<mode>/review" the end-of-game
mistakes review.
Each screen lives in its own module under ui/.
"""

import asyncio

import flet as ft

import i18n
from countries import load_countries, with_capitals
from game import MODES
from progress import KEY_PREFIX as PROGRESS_PREFIX, MISTAKES_PREFIX
from ui.code_store import CodeStore
from ui.game_screen import GameScreen
from ui.home_screen import HomeScreen
from ui.preferences import PreferenceStore
from ui.progress_screen import ProgressScreen
from ui.record_store import RecordStore
from ui.review_screen import ReviewScreen
from ui.settings import PRACTICE, PRACTICE_SETTINGS
from ui.settings_screen import SettingsScreen
from ui.setup_screen import SetupScreen
from ui import theme
from ui.theme import MAIN_FONT, MAIN_FONT_FILE


async def phone_languages(page):
    """The phone's languages, most preferred first ("pt", "en", ...)."""
    try:
        info = await page.get_device_info()
        return [locale.language_code for locale in info.locales]
    except Exception:  # a platform that doesn't report them: use the default
        return []


async def main(page: ft.Page):
    page.fonts = {MAIN_FONT: MAIN_FONT_FILE}
    page.theme = ft.Theme(font_family=MAIN_FONT)

    store = RecordStore()
    progress = CodeStore(PROGRESS_PREFIX)  # flags guessed right, per mode
    mistakes = CodeStore(MISTAKES_PREFIX)  # flags still missed, per mode
    preferences = PreferenceStore()

    # Language and theme are needed before any screen is built: the player's
    # choices in Settings, or else the phone's language and the default theme.
    await preferences.load()
    device_language = i18n.device_language(await phone_languages(page))

    def apply_preferences():
        i18n.set_language(preferences.language or device_language)
        theme.set_theme(preferences.theme)

    apply_preferences()

    # The screens. build_screens() creates them all in the current language, and
    # runs again when the player changes it in Settings.
    home = setups = game_screen = review_screen = progress_screen = settings_screen = None

    def go_home():
        page.navigate("/")

    def start_game(settings):
        game_screen.start(settings)
        page.navigate(f"/{settings.mode}/game")

    def start_practice():
        game_screen.start(PRACTICE_SETTINGS)
        page.navigate(f"/{PRACTICE}/game")

    def open_review():
        page.navigate(f"/{game_screen.settings.mode}/review")

    def refresh_all_records():
        for setup in setups.values():
            setup.refresh_records()

    def build_screens():
        nonlocal home, setups, game_screen, review_screen, progress_screen, settings_screen
        countries = load_countries(i18n.language)  # names and capitals in that language
        # Capitals mode only asks about countries that have a capital.
        pools = {"flags": countries, "capitals": with_capitals(countries), "match": countries}
        home = HomeScreen(page.navigate, start_practice, mistakes.count)
        setups = {
            mode: SetupScreen(mode, pools[mode], store, page.navigate, start_game, go_home)
            for mode in MODES
        }
        game_screen = GameScreen(
            page, pools, store, progress, mistakes, preferences, go_home, open_review
        )
        review_screen = ReviewScreen(go_home)
        progress_screen = ProgressScreen(progress, pools, go_home)
        settings_screen = SettingsScreen(
            page, preferences, [store, progress, mistakes], refresh_all_records,
            preferences_changed, go_home,
        )
        refresh_all_records()

    async def preferences_changed():
        # A new language or theme: every screen is built again with it, and the
        # player stays where they were in Settings. Records and progress are kept:
        # they're stored by codes and English keys, which never change.
        section = settings_screen.section
        apply_preferences()
        build_screens()
        settings_screen.section = section
        home.show()  # the new home doesn't need the opening fade-in
        await route_change()

    build_screens()

    # Practice has a game and a review too, but no setup pages.
    game_routes = {f"/{mode}/game" for mode in (*MODES, PRACTICE)}
    review_routes = {f"/{mode}/review" for mode in (*MODES, PRACTICE)}
    shown_route = "/"  # the route on screen before this change

    async def route_change():
        nonlocal shown_route
        # Leaving a game in the middle (home or back) still counts for the record.
        # (Opening the review is only possible after the game ended and was recorded.)
        if shown_route in game_routes and page.route not in game_routes | review_routes:
            await game_screen.record()
            if game_screen.settings.mode in setups:  # Practice has no records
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
            page.views.append(review_screen.view(page.route, game_screen.game))
        page.update()

    def view_pop(e):
        # Runs on the back arrow / Android back gesture.
        page.views.remove(e.view)
        page.navigate(page.views[-1].route)

    page.on_route_change = route_change
    page.on_view_pop = view_pop
    await route_change()

    async def load_saved():
        await asyncio.gather(store.load(), progress.load(), mistakes.load())
        refresh_all_records()
        settings_screen.refresh()
        home.refresh()  # the mistakes count is known now
        page.update()

    # Both at once: the home fades in on time even when there are many records.
    await asyncio.gather(home.fade_in(page), load_saved())


ft.run(main, assets_dir="assets")
