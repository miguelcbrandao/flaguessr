package com.flaguessr.ui

import androidx.compose.animation.core.tween
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.lifecycle.viewmodel.compose.viewModel
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.rememberNavController
import com.flaguessr.core.PRACTICE_SETTINGS
import com.flaguessr.data.AppData
import com.flaguessr.ui.components.Background
import com.flaguessr.ui.game.GameScreen
import com.flaguessr.ui.game.GameViewModel
import com.flaguessr.ui.game.ReviewScreen
import com.flaguessr.ui.home.HomeScreen
import com.flaguessr.ui.setup.SetupScreen
import com.flaguessr.ui.setup.SetupViewModel
import com.flaguessr.ui.theme.FlaguessrTheme

private const val HOME = "home"
private const val SETUP = "setup/{mode}"
private const val GAME = "game"
private const val REVIEW = "review"

@Composable
fun App(data: AppData) {
    val preferences by data.preferences.values.collectAsState()
    var loaded by remember { mutableStateOf(false) }
    LaunchedEffect(Unit) {
        data.load()
        loaded = true
    }
    CompositionLocalProvider(LocalI18n provides data.i18n) {
        FlaguessrTheme(preferences.theme) {
            if (loaded) Routes(data) else Background {}
        }
    }
}

@Composable
private fun Routes(data: AppData) {
    val nav = rememberNavController()
    val pools = remember(data.i18n.language) { data.pools(data.i18n.language) }
    val game: GameViewModel = viewModel {
        GameViewModel(data.records, data.progress, data.mistakes, data.reviews, data.preferences)
    }
    val setups: SetupViewModel = viewModel()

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
                onPractice = { if (game.start(PRACTICE_SETTINGS, pools)) nav.navigate(GAME) },
            )
        }
        composable(SETUP) { entry ->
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
            ReviewScreen(game, onBack = { nav.popBackStack() }, onGone = ::goHome)
        }
    }
}
