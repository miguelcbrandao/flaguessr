package com.flaguessr.ui

import android.app.Activity
import androidx.activity.compose.BackHandler
import androidx.compose.animation.core.tween
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.SideEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalView
import androidx.core.view.WindowCompat
import androidx.lifecycle.viewmodel.compose.viewModel
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.rememberNavController
import com.flaguessr.core.PRACTICE_SETTINGS
import com.flaguessr.data.AppData
import com.flaguessr.ui.components.Background
import com.flaguessr.ui.components.LocalSfx
import com.flaguessr.ui.daily.DailyScreen
import com.flaguessr.ui.daily.DailyViewModel
import com.flaguessr.ui.game.GameScreen
import com.flaguessr.ui.guess.GuessScreen
import com.flaguessr.ui.guess.GuessViewModel
import com.flaguessr.ui.game.GameViewModel
import com.flaguessr.ui.game.ReviewScreen
import com.flaguessr.ui.home.HomeScreen
import com.flaguessr.ui.progress.ProgressScreen
import com.flaguessr.ui.settings.SettingsScreen
import com.flaguessr.ui.setup.SetupScreen
import com.flaguessr.ui.setup.SetupViewModel
import com.flaguessr.ui.theme.FlaguessrTheme
import com.flaguessr.ui.theme.Theme

private const val HOME = "home"
private const val SETUP = "setup/{mode}"
private const val GAME = "game"
private const val REVIEW = "review"
private const val PROGRESS = "progress"
private const val SETTINGS = "settings"
private const val DAILY = "daily"
private const val GUESS_ROUTE = "guess"

/** `deviceLanguage`: the phone's language, used until the player picks one in Settings. */
@Composable
fun App(data: AppData, deviceLanguage: String) {
    val preferences by data.preferences.values.collectAsState()
    var loaded by remember { mutableStateOf(false) }
    LaunchedEffect(Unit) {
        data.load()
        loaded = true
    }
    val language = preferences.language ?: deviceLanguage
    data.i18n.setLanguage(language)
    val context = LocalContext.current
    val sounds = remember { SoundPlayer(context) }
    DisposableEffect(Unit) { onDispose { sounds.release() } }
    val sfx = remember { { name: String -> sounds.play(name, data.preferences.values.value.sfxVolume) } }
    CompositionLocalProvider(
        LocalI18n provides data.i18n, LocalLanguage provides language, LocalSfx provides sfx,
    ) {
        FlaguessrTheme(preferences.theme) {
            SystemBarIcons(Theme.current.isDark)
            if (loaded) Routes(data, language) else Background {}
        }
    }
}

/** Light status and navigation bar icons on the dark themes, dark ones on the light themes. */
@Composable
private fun SystemBarIcons(dark: Boolean) {
    val view = LocalView.current
    SideEffect {
        val window = (view.context as? Activity)?.window ?: return@SideEffect
        WindowCompat.getInsetsController(window, view).apply {
            isAppearanceLightStatusBars = !dark
            isAppearanceLightNavigationBars = !dark
        }
    }
}

@Composable
private fun Routes(data: AppData, language: String) {
    val nav = rememberNavController()
    val pools = remember(language) { data.pools(language) }
    val game: GameViewModel = viewModel {
        GameViewModel(data.records, data.progress, data.mistakes, data.reviews, data.preferences)
    }
    val setups: SetupViewModel = viewModel()
    val daily: DailyViewModel = viewModel {
        DailyViewModel(data.daily, data.reviews, data.dailyCountries, data.schedule)
    }
    val guess: GuessViewModel = viewModel {
        GuessViewModel(data.guess, data.progress, data.reviews, data.dailyCountries, data.guessAnswers)
    }
    val activity = LocalContext.current as Activity
    val sfx = LocalSfx.current
    SideEffect {
        game.sounds = sfx
        daily.sounds = sfx
        guess.sounds = sfx
        game.requestReview = { requestPlayReview(activity) }
        daily.requestReview = { requestPlayReview(activity) }
    }

    /** The system back plays the click, like the app's own back buttons. */
    @Composable
    fun BackClick() = BackHandler {
        sfx("click")
        nav.popBackStack()
    }

    fun goHome() = nav.popBackStack(HOME, inclusive = false)
    fun leaveGame(to: () -> Unit) {
        game.exit()
        to()
    }

    NavHost(
        nav, startDestination = HOME,
        enterTransition = { fadeIn(tween(250)) }, exitTransition = { fadeOut(tween(250)) },
    ) {
        composable(HOME) {
            HomeScreen(
                data,
                onMode = { nav.navigate("setup/$it") },
                onProgress = { nav.navigate(PROGRESS) },
                onSettings = { nav.navigate(SETTINGS) },
                onPractice = { if (game.start(PRACTICE_SETTINGS, pools)) nav.navigate(GAME) },
                onDaily = {
                    daily.open()
                    nav.navigate(DAILY)
                },
                onGuess = {
                    guess.open()
                    nav.navigate(GUESS_ROUTE)
                },
            )
        }
        composable(SETUP) { entry ->
            BackClick()
            val mode = entry.arguments?.getString("mode") ?: return@composable
            SetupScreen(
                setups.states.getValue(mode), pools.getValue(mode), data,
                onBack = { nav.popBackStack() },
                onPlay = { settings -> if (game.start(settings, pools)) nav.navigate(GAME) },
            )
        }
        composable(GAME) {
            GameScreen(
                game, data,
                onHome = { leaveGame(::goHome) },
                onBack = { leaveGame { nav.popBackStack() } },
                onReview = { nav.navigate(REVIEW) },
            )
        }
        composable(REVIEW) {
            BackClick()
            ReviewScreen(game, onBack = { nav.popBackStack() }, onGone = ::goHome)
        }
        composable(PROGRESS) {
            BackClick()
            ProgressScreen(data, pools, onBack = { nav.popBackStack() })
        }
        composable(DAILY) {
            BackClick()
            DailyScreen(daily, data.daily, onHome = ::goHome)
        }
        composable(GUESS_ROUTE) {
            BackClick()
            GuessScreen(guess, data.guess, onHome = ::goHome)
        }
        composable(SETTINGS) {
            BackClick()
            SettingsScreen(data, onBack = { nav.popBackStack() })
        }
    }
}
