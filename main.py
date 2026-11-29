import asyncio

import flet as ft

import i18n
from countries import load_countries, with_capitals
from game import MODES
from progress import KEY_PREFIX as PROGRESS_PREFIX, MISTAKES_PREFIX
from ui.code_store import CodeStore
from ui.daily_screen import DailyPanel
from ui.daily_store import DailyStore
from ui.game_screen import GameScreen
from ui.home_screen import HomeScreen
from ui.preferences import PreferenceStore
from ui.progress_screen import ProgressScreen
from ui.record_store import RecordStore
from ui.review_screen import ReviewScreen
from ui.settings import DAILY, DAILY_SETTINGS, PRACTICE, PRACTICE_SETTINGS
from ui.settings_screen import SettingsScreen
from ui.setup_screen import SetupScreen
from ui import theme
from ui.theme import MAIN_FONT, MAIN_FONT_FILE


async def phone_languages(page):
    """The phone's languages, most preferred first ("pt", "en", ...)."""
    try:
        info = await page.get_device_info()
        return [locale.language_code for locale in info.locales]
    except Exception:
        return []


async def main(page: ft.Page):
    page.fonts = {MAIN_FONT: MAIN_FONT_FILE}
    page.theme = ft.Theme(font_family=MAIN_FONT)

    store = RecordStore()
    progress = CodeStore(PROGRESS_PREFIX)
    mistakes = CodeStore(MISTAKES_PREFIX)
    daily = DailyStore()
    preferences = PreferenceStore()

    await preferences.load()
    device_language = i18n.device_language(await phone_languages(page))

    def apply_preferences():
        i18n.set_language(preferences.language or device_language)
        theme.set_theme(preferences.theme)

    apply_preferences()

    home = setups = game_screen = review_screen = progress_screen = settings_screen = None

    def go_home():
        page.navigate("/")

    def start_game(settings):
        game_screen.start(settings)
        page.navigate(f"/{settings.mode}/game")

    def start_practice():
        game_screen.start(PRACTICE_SETTINGS)
        page.navigate(f"/{PRACTICE}/game")

    def start_daily():
        game_screen.start(DAILY_SETTINGS)
        page.navigate(f"/{DAILY}/game")

    def open_review():
        page.navigate(f"/{game_screen.settings.mode}/review")

    def refresh_all_records():
        for setup in setups.values():
            setup.refresh_records()

    def build_screens():
        nonlocal home, setups, game_screen, review_screen, progress_screen, settings_screen
        countries = load_countries(i18n.language)
        pools = {"flags": countries, "capitals": with_capitals(countries), "match": countries}
        home = HomeScreen(
            page.navigate, start_practice, mistakes.count, DailyPanel(daily, start_daily)
        )
        setups = {
            mode: SetupScreen(mode, pools[mode], store, page.navigate, start_game, go_home)
            for mode in MODES
        }
        game_screen = GameScreen(
            page, pools, store, progress, mistakes, daily, preferences, go_home, open_review
        )
        review_screen = ReviewScreen(go_home)
        progress_screen = ProgressScreen(progress, pools, go_home)
        settings_screen = SettingsScreen(
            page, preferences, [store, progress, mistakes, daily], refresh_all_records,
            preferences_changed, go_home,
        )
        refresh_all_records()

    async def preferences_changed():
        section = settings_screen.section
        apply_preferences()
        build_screens()
        settings_screen.section = section
        home.show()
        await route_change()

    build_screens()

    game_routes = {f"/{mode}/game" for mode in (*MODES, PRACTICE, DAILY)}
    review_routes = {f"/{mode}/review" for mode in (*MODES, PRACTICE, DAILY)}
    shown_route = "/"

    async def route_change():
        nonlocal shown_route
        if shown_route in game_routes and page.route not in game_routes | review_routes:
            await game_screen.record()
            if game_screen.settings.mode in setups:
                setups[game_screen.settings.mode].refresh_records()
        shown_route = page.route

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
        page.views.remove(e.view)
        page.navigate(page.views[-1].route)

    page.on_route_change = route_change
    page.on_view_pop = view_pop
    await route_change()

    async def load_saved():
        await asyncio.gather(store.load(), progress.load(), mistakes.load(), daily.load())
        refresh_all_records()
        settings_screen.refresh()
        await route_change()

    await asyncio.gather(home.fade_in(page), load_saved())


ft.run(main, assets_dir="assets")
