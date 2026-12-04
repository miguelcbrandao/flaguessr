package com.flaguessr.data

import androidx.datastore.core.DataStore
import androidx.datastore.preferences.core.Preferences
import androidx.datastore.preferences.core.edit
import androidx.datastore.preferences.core.intPreferencesKey
import androidx.datastore.preferences.core.stringPreferencesKey
import com.flaguessr.core.GuessStreak
import com.flaguessr.core.addGuessResult
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.first

data class GuessState(
    val deck: List<String> = emptyList(),  // the country asked now is the last
    val guesses: List<String> = emptyList(),  // tries on that country
    val last: String? = null,  // the country finished before it
    val streak: GuessStreak = GuessStreak(),
)

/** Country Guess: the shuffled list, the current country's tries and the streak. */
class GuessStore(private val prefs: DataStore<Preferences>) {
    private val _state = MutableStateFlow(GuessState())
    val state: StateFlow<GuessState> = _state

    suspend fun load() {
        val saved = prefs.data.first()
        _state.value = GuessState(
            deck = split(saved[DECK]),
            guesses = split(saved[GUESSES]),
            last = saved[LAST],
            streak = GuessStreak(saved[STREAK] ?: 0, saved[BEST] ?: 0),
        )
    }

    suspend fun saveDeck(deck: List<String>) {
        _state.value = _state.value.copy(deck = deck.toList())
        prefs.edit { it[DECK] = deck.joinToString(",") }
    }

    suspend fun saveGuesses(guesses: List<String>) {
        _state.value = _state.value.copy(guesses = guesses.toList())
        prefs.edit { it[GUESSES] = guesses.joinToString(",") }
    }

    /** The country leaves the list, won or lost, together with its tries. */
    suspend fun finish(solved: Boolean) {
        val state = _state.value
        val streak = addGuessResult(state.streak, solved)
        val next = GuessState(state.deck.dropLast(1), emptyList(), state.deck.lastOrNull(), streak)
        _state.value = next
        prefs.edit {
            it[DECK] = next.deck.joinToString(",")
            it[GUESSES] = ""
            next.last?.let { code -> it[LAST] = code }
            it[STREAK] = streak.streak
            it[BEST] = streak.best
        }
    }

    /** "Delete records": the streaks go; the list and the current country stay. */
    suspend fun clear() {
        _state.value = _state.value.copy(streak = GuessStreak())
        prefs.edit {
            it.remove(STREAK)
            it.remove(BEST)
        }
    }

    companion object {
        private val DECK = stringPreferencesKey("guess.deck")
        private val GUESSES = stringPreferencesKey("guess.guesses")
        private val LAST = stringPreferencesKey("guess.last")
        private val STREAK = intPreferencesKey("guess.streak")
        private val BEST = intPreferencesKey("guess.best_streak")

        private fun split(text: String?): List<String> = text?.takeIf { it.isNotEmpty() }?.split(",") ?: emptyList()
    }
}
