import asyncio
from datetime import date

import flet as ft
from flet_in_app_review import InAppReview

import i18n
from countries import load_countries, with_capitals
from daily import load_daily_countries, load_schedule
from game import MODES
from progress import KEY_PREFIX as PROGRESS_PREFIX, MISTAKES_PREFIX
from ui.code_store import CodeStore
from ui.daily_screen import ROUTE as DAILY_ROUTE, DailyScreen
from ui.daily_store import DailyStore
from ui.game_screen import GameScreen
from ui.home_screen import HomeScreen
from ui.preferences import PreferenceStore
from ui.progress_screen import ProgressScreen
from ui.record_store import RecordStore
from ui.review_screen import ReviewScreen
from ui.review_store import ReviewStore
from ui.settings import PRACTICE, PRACTICE_SETTINGS
from ui.settings_screen import SettingsScreen
from ui.setup_screen import SetupScreen
from ui import sound, theme
from ui.theme import FONT_FILES, fonts

BACKGROUND_STATES = (ft.AppLifecycleState.INACTIVE, ft.AppLifecycleState.HIDE,
                     ft.AppLifecycleState.PAUSE)


async def phone_languages(page):
    """The phone's languages, most preferred first ("pt", "en", ...)."""
    try:
        info = await page.get_device_info()
        return [locale.language_code for locale in info.locales]
    except Exception:
        return []


async def main(page: ft.Page):
    page.fonts = FONT_FILES

    store = RecordStore()
    progress = CodeStore(PROGRESS_PREFIX)
    mistakes = CodeStore(MISTAKES_PREFIX)
    daily = DailyStore()
    daily_countries, daily_schedule = load_daily_countries(), load_schedule()
    reviews = ReviewStore()
    play_review = InAppReview()
    preferences = PreferenceStore()
    sound.init(page, preferences)

    await preferences.load()
    device_language = i18n.device_language(await phone_languages(page))

    def apply_preferences():
        i18n.set_language(preferences.language or device_language)
        theme.set_theme(preferences.theme)
        page.theme = ft.Theme(font_family=fonts.title)

    apply_preferences()

    home = setups = game_screen = review_screen = progress_screen = settings_screen = None
    daily_screen = None

    def go_home():
        page.navigate("/")

    def start_game(settings):
        game_screen.start(settings)
        page.navigate(f"/{settings.mode}/game")

    def start_practice():
        game_screen.start(PRACTICE_SETTINGS)
        page.navigate(f"/{PRACTICE}/game")

    def start_daily():
        daily_screen.open()
        page.navigate(DAILY_ROUTE)

    async def game_ended(good_moment):
        """True if Play was asked for a review."""
        await reviews.finish_game()
        today = date.today()
        if not (good_moment and reviews.may_ask(today)):
            return False
        try:
            reached_play = await play_review.request_review()
        except Exception:  # no Play on desktop/web
            return False
        if reached_play:
            await reviews.asked(today)
        return bool(reached_play)

    async def new_day():
        if page.route == "/":
            home.refresh()

    def open_review():
        page.navigate(f"/{game_screen.settings.mode}/review")

    def refresh_all_records():
        for setup in setups.values():
            setup.refresh_records()

    def build_screens():
        nonlocal home, setups, game_screen, review_screen, progress_screen, settings_screen
        nonlocal daily_screen
        countries = load_countries(i18n.language)
        pools = {"flags": countries, "capitals": with_capitals(countries), "match": countries}
        daily_screen = DailyScreen(page, daily_countries, daily_schedule, daily, go_home,
                                   game_ended, new_day)
        daily_screen.on_play = start_daily
        home = HomeScreen(
            page.navigate, start_practice, mistakes.count, daily_screen.home_card,
            store.best_of_mode,
        )
        setups = {
            mode: SetupScreen(mode, pools[mode], store, start_game)
            for mode in MODES
        }
        game_screen = GameScreen(
            page, pools, store, progress, mistakes, preferences, go_home, open_review,
            game_ended,
        )
        review_screen = ReviewScreen(go_home)
        progress_screen = ProgressScreen(progress, pools)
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

    game_routes = {f"/{mode}/game" for mode in (*MODES, PRACTICE)}
    review_routes = {f"/{mode}/review" for mode in (*MODES, PRACTICE)}
    shown_route = "/"

    async def route_change():
        nonlocal shown_route
        if page.route in game_routes | review_routes and game_screen.game is None:
            page.route = "/"  # a web page reopened on a game that no longer exists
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
        if page.route == DAILY_ROUTE:
            page.views.append(daily_screen.view())
        for mode, setup in setups.items():
            if not page.route.startswith(f"/{mode}"):
                continue
            page.views.append(setup.view())
        if page.route in game_routes | review_routes:
            mode = game_screen.settings.mode
            page.views.append(game_screen.view(f"/{mode}/game"))
        if page.route in review_routes:
            page.views.append(review_screen.view(page.route, game_screen.game))
        page.update()

    def view_pop(e):
        sound.play("click")
        page.views.remove(e.view)
        page.navigate(page.views[-1].route)

    def lifecycle_change(e):
        if e.state in BACKGROUND_STATES and page.route in game_routes:
            game_screen.app_hidden()

    page.on_route_change = route_change
    page.on_view_pop = view_pop
    page.on_app_lifecycle_state_change = lifecycle_change
    await route_change()

    async def load_saved():
        await asyncio.gather(
            store.load(), progress.load(), mistakes.load(), daily.load(), reviews.load()
        )
        refresh_all_records()
        settings_screen.refresh()
        await route_change()

    await asyncio.gather(home.fade_in(page), load_saved())

    async def daily_clock():
        shown_day = date.today()
        while True:
            await asyncio.sleep(1)
            today = date.today()
            await daily_screen.tick(today != shown_day)
            shown_day = today

    page.run_task(daily_clock)


ft.run(main, assets_dir="assets")
