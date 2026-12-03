package com.flaguessr.core

import kotlinx.serialization.json.Json
import kotlinx.serialization.json.JsonElement

/** Reads a file under assets/ ("i18n/pt/ui.json"); null if it doesn't exist.
 *  The app reads the APK's assets, the tests read the folder on disk. */
fun interface AssetReader {
    fun read(path: String): String?
}

internal fun AssetReader.json(path: String): JsonElement? = read(path)?.let(Json::parseToJsonElement)
