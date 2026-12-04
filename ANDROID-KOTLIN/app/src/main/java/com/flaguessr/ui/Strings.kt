package com.flaguessr.ui

import androidx.compose.runtime.Composable
import androidx.compose.runtime.staticCompositionLocalOf
import com.flaguessr.core.I18n

val LocalI18n = staticCompositionLocalOf<I18n> { error("No I18n provided") }

/** The current language code: a new value redraws every screen in that language. */
val LocalLanguage = staticCompositionLocalOf { "" }

/** A screen text in the current language: t("setup.play", "count" to 10). */
@Composable
fun t(key: String, vararg values: Pair<String, Any>): String {
    LocalLanguage.current
    return LocalI18n.current.t(key, *values)
}
