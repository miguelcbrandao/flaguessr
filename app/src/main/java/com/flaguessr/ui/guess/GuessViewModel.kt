package com.flaguessr.ui.guess

import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.flaguessr.core.DailyCountry
import com.flaguessr.core.GUESS
import com.flaguessr.core.deckOrNew
import com.flaguessr.core.isFinished
import com.flaguessr.core.solvedOn
import com.flaguessr.data.CodeStore
import com.flaguessr.data.GuessStore
import com.flaguessr.data.ReviewStore
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlin.random.Random

private const val SOLVED_PAUSE_MS = 1000L

/** Country Guess: the country asked now, its tries (saved after each one) and when to show the end. */
class GuessViewModel(
    private val store: GuessStore,
    private val progress: CodeStore,
    private val reviews: ReviewStore,
    val countries: Map<String, DailyCountry>,
    private val answers: List<String>,
    private val random: Random = Random.Default,
) : ViewModel() {
    var sounds: (String) -> Unit = {}

    var answer by mutableStateOf("")
        private set
    var guesses by mutableStateOf(emptyList<String>())
        private set
    var showEnd by mutableStateOf(false)
        private set
    private var busy = false
    private var finishing = false

    val finished: Boolean get() = answer.isNotEmpty() && isFinished(guesses, answer)

    /** The saved country and its tries, or the next one once a game is over. Waits while one is ending. */
    fun open() {
        if (finishing) return
        val state = store.state.value
        val deck = deckOrNew(state.deck, answers, state.last, random)
        answer = deck.last()
        guesses = if (deck === state.deck) state.guesses else emptyList()
        showEnd = false
        busy = deck !== state.deck
        if (busy) viewModelScope.launch {
            store.saveDeck(deck)
            store.saveGuesses(emptyList())
            busy = false
        }
    }

    fun guess(code: String) {
        if (busy || finished || code in guesses) return
        busy = true
        guesses = guesses + code
        val done = finished
        finishing = done
        val tries = solvedOn(guesses, answer)
        sounds(if (tries != null) "confirmation" else if (done) "error" else "click")
        viewModelScope.launch {
            store.saveGuesses(guesses)
            if (done) finish(tries) else busy = false
        }
    }

    private suspend fun finish(tries: Int?) {
        if (tries != null) progress.add(GUESS, answer)
        store.finish(solved = tries != null)
        delay(SOLVED_PAUSE_MS)
        showEnd = true
        finishing = false
        sounds(if (tries != null) "win" else "game_over")
        reviews.finishGame()
    }
}
