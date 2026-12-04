package com.flaguessr.ui.daily

import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.flaguessr.core.DailyCountry
import com.flaguessr.core.answerOf
import com.flaguessr.core.dayIndex
import com.flaguessr.core.goodDaily
import com.flaguessr.core.isFinished
import com.flaguessr.core.solvedOn
import com.flaguessr.core.solvesTotal
import com.flaguessr.data.DailyStore
import com.flaguessr.data.ReviewStore
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import java.time.LocalDate

private const val SOLVED_PAUSE_MS = 1000L

/** Today's daily challenge: the tries so far, saved after each one, and when to show the end. */
class DailyViewModel(
    private val store: DailyStore,
    private val reviews: ReviewStore,
    val countries: Map<String, DailyCountry>,
    private val schedule: List<String>,
    private val today: () -> LocalDate = LocalDate::now,
) : ViewModel() {
    var sounds: (String) -> Unit = {}
    var requestReview: suspend () -> Boolean = { false }

    var date by mutableStateOf<LocalDate?>(null)
        private set
    var day by mutableIntStateOf(0)
        private set
    var answer by mutableStateOf("")
        private set
    var guesses by mutableStateOf(emptyList<String>())
        private set
    var showEnd by mutableStateOf(false)
        private set
    private var busy = false

    val finished: Boolean get() = isFinished(guesses, answer)

    /** Today's game as saved: from the first try, the middle or the end. */
    fun open() {
        val now = today()
        date = now
        day = dayIndex(now)
        answer = answerOf(day, schedule)
        guesses = store.guessesFor(day)
        busy = false
        showEnd = finished
    }

    fun guess(code: String) {
        if (busy || finished || code in guesses) return
        busy = true
        guesses = guesses + code
        val done = finished
        val tries = solvedOn(guesses, answer)
        sounds(if (tries != null) "confirmation" else if (done) "error" else "click")
        viewModelScope.launch {
            store.saveGuesses(day, guesses)
            if (done) finish(tries) else busy = false
        }
    }

    private suspend fun finish(tries: Int?) {
        store.finish(day, tries)
        val state = store.state.value
        val moment = goodDaily(tries, solvesTotal(state.stats), state.reviewAsked)
        delay(SOLVED_PAUSE_MS)
        showEnd = true
        sounds(if (tries != null) "win" else "game_over")
        reviews.finishGame()
        val now = today()
        if (moment && reviews.mayAsk(now) && requestReview()) {
            reviews.asked(now)
            store.markReviewAsked()
        }
    }

    /** Past midnight a finished game gives way to the new day's; one in progress stays. */
    fun checkNewDay() {
        if (date != null && today() != date && finished) open()
    }
}
