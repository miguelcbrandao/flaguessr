package com.flaguessr.data

import androidx.datastore.core.DataStore
import androidx.datastore.preferences.core.Preferences
import androidx.datastore.preferences.core.booleanPreferencesKey
import androidx.datastore.preferences.core.edit
import androidx.datastore.preferences.core.intPreferencesKey
import androidx.datastore.preferences.core.stringPreferencesKey
import com.flaguessr.core.Daily
import com.flaguessr.core.Stats
import com.flaguessr.core.addResult
import com.flaguessr.core.todaysGuesses
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.first
import kotlinx.serialization.json.Json
import kotlinx.serialization.json.JsonNull
import kotlinx.serialization.json.JsonPrimitive
import kotlinx.serialization.json.buildJsonObject
import kotlinx.serialization.json.int
import kotlinx.serialization.json.intOrNull
import kotlinx.serialization.json.jsonArray
import kotlinx.serialization.json.jsonObject
import kotlinx.serialization.json.jsonPrimitive
import kotlinx.serialization.json.put
import kotlinx.serialization.json.putJsonArray

data class DailyState(
    val day: Int? = null,
    val guesses: List<String> = emptyList(),
    val stats: Stats = Stats(),
    val reviewAsked: Boolean = false,
)

/** Today's tries, saved after each one, and the stats over the days. */
class DailyStore(private val prefs: DataStore<Preferences>) {
    private val _state = MutableStateFlow(DailyState())
    val state: StateFlow<DailyState> = _state

    suspend fun load() {
        val saved = prefs.data.first()
        _state.value = DailyState(
            day = saved[DAY],
            guesses = saved[GUESSES]?.takeIf { it.isNotEmpty() }?.split(",") ?: emptyList(),
            stats = saved[STATS]?.let(::decodeStats) ?: Stats(),
            reviewAsked = saved[REVIEW_ASKED] == true,
        )
    }

    fun guessesFor(today: Int): List<String> = todaysGuesses(_state.value.day, _state.value.guesses, today)

    suspend fun saveGuesses(today: Int, guesses: List<String>) {
        _state.value = _state.value.copy(day = today, guesses = guesses.toList())
        prefs.edit {
            it[DAY] = today
            it[GUESSES] = guesses.joinToString(",")
        }
    }

    suspend fun finish(today: Int, tries: Int?) {
        val stats = addResult(_state.value.stats, today, tries)
        _state.value = _state.value.copy(stats = stats)
        prefs.edit { it[STATS] = encodeStats(stats) }
    }

    suspend fun markReviewAsked() {
        _state.value = _state.value.copy(reviewAsked = true)
        prefs.edit { it[REVIEW_ASKED] = true }
    }

    /** "Delete records": the stats go; today's game stays, so it can't be played twice. */
    suspend fun clear() {
        _state.value = _state.value.copy(stats = Stats())
        prefs.edit { it.remove(STATS) }
    }

    companion object {
        private val DAY = intPreferencesKey("challenge.day")
        private val GUESSES = stringPreferencesKey("challenge.guesses")
        private val STATS = stringPreferencesKey("challenge.stats")
        private val REVIEW_ASKED = booleanPreferencesKey("challenge.review_asked")

        fun encodeStats(stats: Stats): String = buildJsonObject {
            put("streak", stats.streak)
            put("best_streak", stats.bestStreak)
            put("played", stats.played)
            put("last_played", stats.lastPlayed?.let(::JsonPrimitive) ?: JsonNull)
            put("last_solved", stats.lastSolved?.let(::JsonPrimitive) ?: JsonNull)
            putJsonArray("solves") { stats.solves.forEach { add(JsonPrimitive(it)) } }
        }.toString()

        fun decodeStats(text: String): Stats {
            val json = Json.parseToJsonElement(text).jsonObject
            return Stats(
                streak = json.getValue("streak").jsonPrimitive.int,
                bestStreak = json.getValue("best_streak").jsonPrimitive.int,
                played = json.getValue("played").jsonPrimitive.int,
                lastPlayed = json["last_played"]?.jsonPrimitive?.intOrNull,
                lastSolved = json["last_solved"]?.jsonPrimitive?.intOrNull,
                solves = padSolves(json.getValue("solves").jsonArray.map { it.jsonPrimitive.int }),
            )
        }

        /** Stats saved with fewer tries keep their failed count in the last slot. */
        private fun padSolves(solves: List<Int>): List<Int> {
            val size = Daily.MAX_TRIES + 1
            if (solves.size >= size || solves.isEmpty()) return solves
            return solves.dropLast(1) + List(size - solves.size) { 0 } + solves.last()
        }
    }
}
