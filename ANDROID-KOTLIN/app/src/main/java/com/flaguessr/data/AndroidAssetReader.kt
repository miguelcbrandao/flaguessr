package com.flaguessr.data

import android.content.res.AssetManager
import com.flaguessr.core.AssetReader
import java.io.FileNotFoundException

/** The assets/ folder packed in the APK. */
class AndroidAssetReader(private val assets: AssetManager) : AssetReader {
    override fun read(path: String): String? = try {
        assets.open(path).bufferedReader().use { it.readText() }
    } catch (_: FileNotFoundException) {
        null
    }
}
