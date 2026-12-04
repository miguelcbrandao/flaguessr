package com.flaguessr.data

import androidx.datastore.core.DataStore
import androidx.datastore.preferences.core.Preferences
import androidx.datastore.preferences.core.edit
import androidx.datastore.preferences.core.intPreferencesKey
import androidx.datastore.preferences.core.stringPreferencesKey
import com.flaguessr.core.mayAsk
import kotlinx.coroutines.flow.first
import java.time.LocalDate

/** Not cleared by "Delete records": a reset would let the asks start over. */
class ReviewStore(private val prefs: DataStore<Preferences>) {
    var gamesFinished = 0
        private set
    var asks = 0
        private set
    var lastAsk: LocalDate? = null
        private set

    suspend fun load() {
        val saved = prefs.data.first()
        gamesFinished = saved[GAMES] ?: 0
        asks = saved[ASKS] ?: 0
        lastAsk = saved[LAST_ASK]?.let(LocalDate::parse)
    }

    fun mayAsk(today: LocalDate): Boolean = mayAsk(gamesFinished, asks, lastAsk, today)

    suspend fun finishGame() {
        gamesFinished += 1
        prefs.edit { it[GAMES] = gamesFinished }
    }

    suspend fun asked(today: LocalDate) {
        asks += 1
        lastAsk = today
        prefs.edit {
            it[ASKS] = asks
            it[LAST_ASK] = today.toString()
        }
    }

    private companion object {
        val GAMES = intPreferencesKey("review.games")
        val ASKS = intPreferencesKey("review.asks")
        val LAST_ASK = stringPreferencesKey("review.last_ask")
    }
}
