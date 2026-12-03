package com.flaguessr.ui.theme

import android.content.res.AssetManager
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.remember
import androidx.compose.runtime.staticCompositionLocalOf
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.Font
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import com.flaguessr.core.brightnessOf
import com.flaguessr.core.resolveTheme
import com.flaguessr.core.styleOf

enum class FontRole { TITLE, SMALL, NUMBER }

/** Font families by role. A role without a bold file gets a fake bold. */
class Fonts(
    private val title: FontFamily,
    private val small: FontFamily,
    private val number: FontFamily,
) {
    fun family(role: FontRole): FontFamily = when (role) {
        FontRole.TITLE -> title
        FontRole.SMALL -> small
        FontRole.NUMBER -> number
    }
}

private fun pair(assets: AssetManager, regular: String, bold: String) = FontFamily(
    Font(regular, assets, FontWeight.Normal),
    Font(bold, assets, FontWeight.Bold),
)

fun themeFonts(style: String, assets: AssetManager): Fonts = if (style == "modern") {
    Fonts(
        title = pair(assets, "fonts/Fredoka/Fredoka-SemiBold.ttf", "fonts/Fredoka/Fredoka-Bold.ttf"),
        small = pair(assets, "fonts/Nunito/Nunito-SemiBold.ttf", "fonts/Nunito/Nunito-ExtraBold.ttf"),
        number = pair(assets, "fonts/Nunito/Nunito-SemiBold.ttf", "fonts/Nunito/Nunito-ExtraBold.ttf"),
    )
} else {
    val fell = FontFamily(Font("fonts/IMFellEnglishSC-Regular.ttf", assets, FontWeight.Normal))
    Fonts(title = fell, small = fell, number = FontFamily.Default)  // numbers in Roboto
}

/** The theme a screen is drawn with: colors, fonts and the component look. */
class AppTheme(val name: String, val palette: Palette, val fonts: Fonts) {
    val isModern: Boolean get() = styleOf(name) == "modern"
    val isDark: Boolean get() = brightnessOf(name) == "dark"
}

val LocalAppTheme = staticCompositionLocalOf<AppTheme> { error("No theme: wrap the screen in FlaguessrTheme") }

/** Shortcuts for the screens: `Theme.palette.primary`, `Theme.isModern`. */
object Theme {
    val current: AppTheme @Composable get() = LocalAppTheme.current
    val palette: Palette @Composable get() = LocalAppTheme.current.palette
    val isModern: Boolean @Composable get() = LocalAppTheme.current.isModern
}

@Composable
fun FlaguessrTheme(savedName: String?, content: @Composable () -> Unit) {
    val name = resolveTheme(savedName)
    val assets = LocalContext.current.assets
    val theme = remember(name) { AppTheme(name, THEMES.getValue(name), themeFonts(styleOf(name), assets)) }
    val palette = theme.palette
    val colors = if (theme.isDark) {
        darkColorScheme(primary = palette.primary, onPrimary = palette.onPrimary, surface = palette.surface,
            onSurface = palette.textPrimary, background = palette.surface)
    } else {
        lightColorScheme(primary = palette.primary, onPrimary = palette.onPrimary, surface = palette.surface,
            onSurface = palette.textPrimary, background = palette.surface)
    }
    CompositionLocalProvider(LocalAppTheme provides theme) {
        MaterialTheme(colorScheme = colors, content = content)
    }
}
