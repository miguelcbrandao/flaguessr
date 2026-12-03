package com.flaguessr.core

/** A theme is a style × brightness: "modern_dark". The colors live in the app. */
object ThemeNames {
    val STYLES = listOf("classic", "modern")
    val BRIGHTNESSES = listOf("light", "dark")
    const val DEFAULT = "classic_light"
    val OLD_NAMES = mapOf("classic" to "classic_light", "dark" to "classic_dark")
    val ALL = STYLES.flatMap { style -> BRIGHTNESSES.map { themeFor(style, it) } }
}

/** "modern_dark" -> "modern". */
fun styleOf(name: String): String = name.substringBefore("_")

/** "modern_dark" -> "dark". */
fun brightnessOf(name: String): String = name.substringAfter("_")

fun themeFor(style: String, brightness: String): String = "${style}_$brightness"

/** A saved name as a known theme: old names still load, anything else is the default. */
fun resolveTheme(name: String?): String {
    val resolved = ThemeNames.OLD_NAMES[name] ?: name
    return if (resolved in ThemeNames.ALL) resolved!! else ThemeNames.DEFAULT
}
