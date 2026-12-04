package com.flaguessr.ui.game

import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableDoubleStateOf
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.flaguessr.core.Clock
import com.flaguessr.core.Country
import com.flaguessr.core.Game
import com.flaguessr.core.GameSettings
import com.flaguessr.core.MODES
import com.flaguessr.core.PRACTICE
import com.flaguessr.core.answer
import com.flaguessr.core.beatPreviousRecord
import com.flaguessr.core.flagsShown
import com.flaguessr.core.gamePool
import com.flaguessr.core.isOver
import com.flaguessr.core.isUp
import com.flaguessr.core.isWon
import com.flaguessr.core.newGame
import com.flaguessr.core.newMixedGame
import com.flaguessr.core.newRush
import com.flaguessr.core.nextCountry
import com.flaguessr.core.nextRushCountry
import com.flaguessr.core.penalize
import com.flaguessr.core.tick
import com.flaguessr.data.CodeStore
import com.flaguessr.data.PreferenceStore
import com.flaguessr.data.RecordStore
import com.flaguessr.data.ReviewStore
import com.flaguessr.ui.theme.Dimens
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import java.time.LocalDate
import com.flaguessr.core.score as rushScore

enum class Stage { PLAYING, END, RUSH_END }

/** One question on screen; `id` changes with every question, for the slide-in. */
data class Question(val id: Int, val country: Country, val mode: String, val choices: List<Country>, val next: Country?)

private const val RUSH_TICK_MS = 100L
private const val RUSH_WARNING = 10.0  // seconds left when the clock turns red
private const val RUSH_RIGHT_PAUSE = 0.5
private const val RUSH_WRONG_PAUSE = 0.85
private const val PENALTY_TAG_NS = 800_000_000L

/** A game in progress, from the first question to the end screen. It outlives the screens,
 *  so "Play again" and the review of mistakes read the same game. */
class GameViewModel(
    private val records: RecordStore,
    private val progress: CodeStore,
    private val mistakes: CodeStore,
    private val reviews: ReviewStore,
    private val preferences: PreferenceStore,
    private val now: () -> Long = System::nanoTime,
    private val today: () -> LocalDate = LocalDate::now,
) : ViewModel() {
    var sounds: (String) -> Unit = {}
    /** Asks Play for a review; true if the request reached Play. */
    var requestReview: suspend () -> Boolean = { false }

    var settings: GameSettings? = null
        private set
    var game: Game? = null
        private set
    var clock: Clock? = null
        private set
    private var pools: Map<String, List<Country>> = emptyMap()
    private var recorded = false
    private var showingFeedback = false
    private var redUntil = 0L
    private var paused = false
    private var nextId = 0

    var stage by mutableStateOf(Stage.PLAYING)
        private set
    var question by mutableStateOf<Question?>(null)
        private set
    var picked by mutableStateOf<Int?>(null)  // the answer being shown
        private set
    var leaving by mutableStateOf(false)  // the question slides out
        private set
    var score by mutableIntStateOf(0)
        private set
    var lives by mutableStateOf<Int?>(null)
        private set
    var shown by mutableIntStateOf(0)
        private set
    var total by mutableIntStateOf(0)
        private set
    var newRecord by mutableStateOf(false)
        private set
    var clockLeft by mutableDoubleStateOf(0.0)
        private set
    var clockRed by mutableStateOf(false)
        private set
    var penaltyShown by mutableStateOf(false)
        private set
    var leaveAsked by mutableStateOf(false)
        private set

    /** False if there is nothing to play (practice without mistakes). */
    fun start(settings: GameSettings, pools: Map<String, List<Country>>): Boolean {
        this.settings = settings
        this.pools = pools
        return restart()
    }

    /** "Play again" keeps the settings. */
    fun restart(): Boolean {
        val settings = settings ?: return false
        val game = when {
            settings.mode == PRACTICE -> {
                val questions = MODES.flatMap { mode ->
                    pools.getValue(mode).filter { it.code in mistakes.known(mode) }.map { mode to it }
                }
                if (questions.isEmpty()) return false
                newMixedGame(questions, pools.getValue("flags"))
            }
            settings.rush != null -> newRush(gamePool(pools.getValue(settings.mode), settings.tiers, settings.region), settings.mode)
            else -> newGame(
                gamePool(pools.getValue(settings.mode), settings.tiers, settings.region),
                unlimitedLives = settings.unlimitedLives, flagCount = settings.flagCount, mode = settings.mode,
            )
        }
        this.game = game
        recorded = false
        clock = settings.rush?.let { Clock(it) }
        paused = false
        leaveAsked = false
        redUntil = 0L
        penaltyShown = false
        newRecord = false
        if (clock != null) nextRushCountry(game) else nextCountry(game)
        stage = Stage.PLAYING
        showQuestion(game)
        updateStatus(game)
        clock?.let { c -> viewModelScope.launch { runClock(game, c) } }
        return true
    }

    fun choose(index: Int) {
        val game = game ?: return
        if (showingFeedback || stage != Stage.PLAYING) return
        showingFeedback = true
        val asked = game.current!!
        val correct = answer(game, game.choices[index])
        picked = index
        val clock = clock
        if (clock != null && !correct) {
            penalize(clock)
            redUntil = now() + PENALTY_TAG_NS
            penaltyShown = true
            paintClock(clock)
        }
        updateStatus(game)
        sounds(if (correct) "confirmation" else "error")
        val pause = when {
            clock == null -> preferences.values.value.feedbackSeconds
            correct -> RUSH_RIGHT_PAUSE
            else -> RUSH_WRONG_PAUSE
        }
        val mode = game.mode
        viewModelScope.launch {
            coroutineScope {
                launch { delay((pause * 1000).toLong()) }
                if (correct) {
                    launch { progress.add(mode, asked.code) }
                    launch { mistakes.remove(mode, asked.code) }
                } else {
                    launch { mistakes.add(mode, asked.code) }
                }
            }
            if (this@GameViewModel.game !== game) return@launch  // another game started
            when {
                clock != null -> {
                    if (isUp(clock)) return@launch  // the clock ends the game
                    slideOut()
                    if (this@GameViewModel.game !== game || isUp(clock)) return@launch
                    nextRushCountry(game)
                    showQuestion(game)
                }
                isOver(game) -> {
                    val previousBest = records.best(settings!!)
                    val record = record()
                    newRecord = record
                    stage = Stage.END
                    sounds(if (isWon(game)) "win" else "game_over")
                    gameEnded(goodMoment(game, previousBest))
                }
                else -> {
                    slideOut()
                    nextCountry(game)
                    showQuestion(game)
                    updateStatus(game)
                }
            }
        }
    }

    /** The player left the game screens (✕, home or back): the score counts as it is. */
    fun exit() {
        viewModelScope.launch { record() }
    }

    fun askLeave() {
        paused = true
        leaveAsked = true
    }

    /** The app left the screen: a running clock stops and the leave question waits for the player. */
    fun appHidden() {
        if (clock != null && !recorded && !leaveAsked) askLeave()
    }

    fun stay() {
        paused = false
        leaveAsked = false
    }

    fun confirmLeave() {
        leaveAsked = false
    }

    /** Once per game, also when the player leaves in the middle. True if a new record. */
    private suspend fun record(): Boolean {
        val game = game ?: return false
        if (recorded) return false
        recorded = true
        val settings = settings!!
        if (settings.mode == PRACTICE) return false
        return records.submit(settings, if (clock != null) rushScore(game) else game.score)
    }

    private suspend fun slideOut() {
        leaving = true
        delay(Dimens.FLAG_OUT_MS.toLong())
    }

    private fun showQuestion(game: Game) {
        showingFeedback = false
        picked = null
        leaving = false
        question = Question(nextId++, game.current!!, game.mode, game.choices, game.remaining.lastOrNull())
    }

    private fun updateStatus(game: Game) {
        score = if (clock != null) rushScore(game) else game.score
        lives = game.lives
        shown = flagsShown(game)
        total = game.total
    }

    private suspend fun runClock(game: Game, clock: Clock) {
        paintClock(clock)
        var last = now()
        while (this.game === game && !recorded && !isUp(clock)) {
            delay(RUSH_TICK_MS)
            val time = now()
            if (!paused) tick(clock, (time - last) / 1e9)
            last = time
            if (this.game !== game) return
            paintClock(clock)
        }
        if (this.game === game && !recorded) {
            val previousBest = records.best(settings!!)
            val record = record()
            newRecord = record
            stage = Stage.RUSH_END
            sounds(if (record) "win" else "game_over")
            gameEnded(goodMoment(game, previousBest))
        }
    }

    private fun paintClock(clock: Clock) {
        val time = now()
        clockLeft = clock.left
        clockRed = clock.left <= RUSH_WARNING || time < redUntil
        if (time >= redUntil) penaltyShown = false
    }

    /** The end of a game worth a review request (rules in Review.kt). */
    private fun goodMoment(game: Game, previousBest: Int?): Boolean = when {
        settings!!.mode == PRACTICE -> mistakes.count() == 0
        clock != null -> beatPreviousRecord(true, previousBest, rushScore(game))
        else -> beatPreviousRecord(isWon(game), previousBest, game.score)
    }

    private suspend fun gameEnded(goodMoment: Boolean) {
        reviews.finishGame()
        val date = today()
        if (goodMoment && reviews.mayAsk(date) && requestReview()) reviews.asked(date)
    }
}
