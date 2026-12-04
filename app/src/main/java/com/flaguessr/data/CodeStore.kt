package com.flaguessr.data

import androidx.datastore.core.DataStore
import androidx.datastore.preferences.core.Preferences
import androidx.datastore.preferences.core.edit
import androidx.datastore.preferences.core.stringPreferencesKey
import com.flaguessr.core.MODES
import com.flaguessr.core.decode
import com.flaguessr.core.encode
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.first

/** A set of country codes per mode on the device: progress or mistakes, by prefix. */
class CodeStore(
    private val prefs: DataStore<Preferences>,
    private val prefix: String,
    private val modes: List<String> = MODES,
) {
    private val _codes = MutableStateFlow(modes.associateWith { emptySet<String>() })
    val codes: StateFlow<Map<String, Set<String>>> = _codes

    private fun key(mode: String) = stringPreferencesKey(prefix + mode)

    /** Read every mode's codes into memory. Call once when the app starts. */
    suspend fun load() {
        val saved = prefs.data.first()
        _codes.value = modes.associateWith { decode(saved[key(it)]) }
    }

    fun known(mode: String): Set<String> = _codes.value.getValue(mode)

    /** How many codes, in every mode together. */
    fun count(): Int = _codes.value.values.sumOf { it.size }

    suspend fun add(mode: String, code: String) = change(mode, code, add = true)

    suspend fun remove(mode: String, code: String) = change(mode, code, add = false)

    private suspend fun change(mode: String, code: String, add: Boolean) {
        val codes = known(mode)
        if ((code in codes) == add) return
        val changed = if (add) codes + code else codes - code
        _codes.value += mode to changed
        prefs.edit { it[key(mode)] = encode(changed) }
    }

    /** Forget every mode's codes, on the device and in memory. */
    suspend fun clear() {
        prefs.edit { all -> modes.forEach { all.remove(key(it)) } }
        _codes.value = modes.associateWith { emptySet() }
    }
}
