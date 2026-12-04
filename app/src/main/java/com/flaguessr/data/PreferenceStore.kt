package com.flaguessr.data

import androidx.datastore.core.DataStore
import androidx.datastore.preferences.core.Preferences
import androidx.datastore.preferences.core.booleanPreferencesKey
import androidx.datastore.preferences.core.doublePreferencesKey
import androidx.datastore.preferences.core.edit
import androidx.datastore.preferences.core.stringPreferencesKey
import com.flaguessr.core.LANGUAGES
import com.flaguessr.core.Preferences as Prefs
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.first

data class PlayerPreferences(
    val colorblind: Boolean = false,
    val feedbackSpeed: String = Prefs.DEFAULT_FEEDBACK,
    val language: String? = null,  // null = the phone's language
    val theme: String? = null,  // null = the default theme
    val layout: String = Prefs.LAYOUTS[0],
    val sfxVolume: Double = Prefs.DEFAULT_SFX_VOLUME,  // 0.0 (off) to 1.0
) {
    val feedbackSeconds: Double get() = Prefs.FEEDBACK_SPEEDS.getValue(feedbackSpeed)
}

/** The player's app-wide settings, saved on the device. Not the same as GameSettings. */
class PreferenceStore(private val prefs: DataStore<Preferences>) {
    private val _values = MutableStateFlow(PlayerPreferences())
    val values: StateFlow<PlayerPreferences> = _values

    suspend fun load() {
        val saved = prefs.data.first()
        val defaults = PlayerPreferences()
        _values.value = PlayerPreferences(
            colorblind = saved[COLORBLIND] ?: defaults.colorblind,
            feedbackSpeed = saved[FEEDBACK]?.takeIf { it in Prefs.FEEDBACK_SPEEDS } ?: defaults.feedbackSpeed,
            language = saved[LANGUAGE]?.takeIf { it in LANGUAGES },
            theme = saved[THEME],
            layout = saved[LAYOUT]?.takeIf { it in Prefs.LAYOUTS } ?: defaults.layout,
            sfxVolume = saved[SFX_VOLUME]?.takeIf { it in 0.0..1.0 } ?: defaults.sfxVolume,
        )
    }

    suspend fun setColorblind(on: Boolean) {
        _values.value = _values.value.copy(colorblind = on)
        prefs.edit { it[COLORBLIND] = on }
    }

    suspend fun setLanguage(code: String) {
        _values.value = _values.value.copy(language = code)
        prefs.edit { it[LANGUAGE] = code }
    }

    suspend fun setTheme(name: String) {
        _values.value = _values.value.copy(theme = name)
        prefs.edit { it[THEME] = name }
    }

    suspend fun setFeedbackSpeed(label: String) {
        _values.value = _values.value.copy(feedbackSpeed = label)
        prefs.edit { it[FEEDBACK] = label }
    }

    suspend fun setLayout(layout: String) {
        _values.value = _values.value.copy(layout = layout)
        prefs.edit { it[LAYOUT] = layout }
    }

    suspend fun setSfxVolume(volume: Double) {
        val clamped = volume.coerceIn(0.0, 1.0)
        _values.value = _values.value.copy(sfxVolume = clamped)
        prefs.edit { it[SFX_VOLUME] = clamped }
    }

    private companion object {
        val COLORBLIND = booleanPreferencesKey("pref.colorblind")
        val FEEDBACK = stringPreferencesKey("pref.feedback")
        val LANGUAGE = stringPreferencesKey("pref.language")
        val THEME = stringPreferencesKey("pref.theme")
        val LAYOUT = stringPreferencesKey("pref.layout")
        val SFX_VOLUME = doublePreferencesKey("pref.sfx_volume")
    }
}
