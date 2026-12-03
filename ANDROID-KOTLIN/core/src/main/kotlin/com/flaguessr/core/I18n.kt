package com.flaguessr.core

import kotlinx.serialization.json.jsonObject
import kotlinx.serialization.json.jsonPrimitive

val LANGUAGES = linkedMapOf("en" to "English", "pt" to "Português")
const val DEFAULT_LANGUAGE = "en"

private val PLACEHOLDER = Regex("""\{(\w+)\}""")

/** Translations in assets/i18n/<lang>/; anything missing falls back to English. */
class I18n(private val assets: AssetReader) {
    private val english = read(DEFAULT_LANGUAGE, "ui")
    private var texts = english

    var language = DEFAULT_LANGUAGE
        private set

    /** One translation file as a map; an empty one if the language lacks it. */
    fun read(language: String, name: String): Map<String, String> {
        val json = assets.json("i18n/$language/$name.json") ?: return emptyMap()
        return json.jsonObject.mapValues { it.value.jsonPrimitive.content }
    }

    /** Screens built before keep their texts: rebuild them after this. */
    fun setLanguage(code: String) {
        language = if (code in LANGUAGES) code else DEFAULT_LANGUAGE
        texts = read(language, "ui")
    }

    /** Missing in this language: English. Missing in English too: the key itself. */
    fun t(key: String, vararg values: Pair<String, Any>): String {
        val text = texts[key]?.ifEmpty { null } ?: english[key]?.ifEmpty { null } ?: key
        if (values.isEmpty()) return text
        val map = values.toMap()
        return PLACEHOLDER.replace(text) { match ->
            map[match.groupValues[1]]?.toString() ?: match.value
        }
    }
}

/** The first of the phone's languages ("pt", "en", ...) that the app has. */
fun deviceLanguage(codes: List<String>): String = codes.firstOrNull { it in LANGUAGES } ?: DEFAULT_LANGUAGE
