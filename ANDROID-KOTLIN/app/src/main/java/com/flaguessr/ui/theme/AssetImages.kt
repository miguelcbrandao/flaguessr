package com.flaguessr.ui.theme

import android.content.res.AssetManager
import android.graphics.BitmapFactory
import android.util.LruCache
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.platform.LocalContext
import com.flaguessr.core.Country

/** Pictures from assets/ (flags, backgrounds), decoded once and kept while there's room. */
object AssetImages {
    private val cache = object : LruCache<String, ImageBitmap>(48 * 1024 * 1024) {
        override fun sizeOf(key: String, value: ImageBitmap) = value.width * value.height * 4
    }

    fun load(assets: AssetManager, path: String): ImageBitmap =
        cache.get(path) ?: assets.open(path).use { BitmapFactory.decodeStream(it) }.asImageBitmap()
            .also { cache.put(path, it) }
}

@Composable
fun assetImage(path: String): ImageBitmap {
    val assets = LocalContext.current.assets
    return remember(path) { AssetImages.load(assets, path) }
}

fun flagPath(country: Country): String = "flags/${country.code.lowercase()}.png"
