package com.flaguessr.data

import androidx.datastore.core.DataStore
import androidx.datastore.preferences.core.Preferences
import androidx.datastore.preferences.core.edit
import androidx.datastore.preferences.core.intPreferencesKey
import com.flaguessr.core.GameSettings
import com.flaguessr.core.RECORD_PREFIX
import com.flaguessr.core.bestOfMode
import com.flaguessr.core.isNewRecord
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.first

/** High scores on the device, mirrored in memory. */
class RecordStore(private val prefs: DataStore<Preferences>) {
    private val _records = MutableStateFlow<Map<String, Int>>(emptyMap())
    val records: StateFlow<Map<String, Int>> = _records

    suspend fun load() {
        _records.value = prefs.data.first().asMap()
            .mapNotNull { (key, value) -> if (key.name.startsWith(RECORD_PREFIX) && value is Int) key.name to value else null }
            .toMap()
    }

    fun best(settings: GameSettings): Int? = _records.value[settings.recordKey]

    fun bestOfMode(mode: String): Int? = bestOfMode(_records.value, mode)

    /** Delete every record, on the device and in memory. */
    suspend fun clear() {
        prefs.edit { all ->
            all.asMap().keys.filter { it.name.startsWith(RECORD_PREFIX) }.forEach { all.remove(it) }
        }
        _records.value = emptyMap()
    }

    /** Save `score` if it beats the record for `settings`. True if it did. */
    suspend fun submit(settings: GameSettings, score: Int): Boolean {
        if (!isNewRecord(score, best(settings))) return false
        val key = settings.recordKey
        _records.value += key to score
        prefs.edit { it[intPreferencesKey(key)] = score }
        return true
    }
}
