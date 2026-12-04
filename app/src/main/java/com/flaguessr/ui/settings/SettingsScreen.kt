package com.flaguessr.ui.settings

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.VolumeUp
import androidx.compose.material.icons.filled.ArrowDropDown
import androidx.compose.material.icons.filled.Palette
import androidx.compose.material.icons.filled.Tune
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.Icon
import androidx.compose.material3.Slider
import androidx.compose.material3.Switch
import androidx.compose.material3.SwitchDefaults
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.flaguessr.core.LANGUAGES
import com.flaguessr.core.Preferences
import com.flaguessr.core.ThemeNames
import com.flaguessr.core.brightnessOf
import com.flaguessr.core.resolveTheme
import com.flaguessr.core.styleOf
import com.flaguessr.core.themeFor
import com.flaguessr.data.AppData
import com.flaguessr.ui.LocalLanguage
import com.flaguessr.ui.components.InkText
import com.flaguessr.ui.components.LocalSfx
import com.flaguessr.ui.components.OptionButton
import com.flaguessr.ui.components.PressableBox
import com.flaguessr.ui.components.Screen
import com.flaguessr.ui.components.StyledButton
import com.flaguessr.ui.t
import com.flaguessr.ui.theme.Dimens
import com.flaguessr.ui.theme.FontRole
import com.flaguessr.ui.theme.THEMES
import com.flaguessr.ui.theme.Theme
import com.flaguessr.ui.theme.assetImage
import com.flaguessr.ui.theme.themeFonts
import kotlinx.coroutines.async
import kotlinx.coroutines.awaitAll
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.launch
import kotlin.math.roundToInt

private val RAIL_WIDTH = 56.dp
private val PAGE_PADDING = 12.dp
private val SETTINGS_GAP = 10.dp
private val STYLE_CARD_HEIGHT = 130.dp
private val SECTIONS = listOf("general" to Icons.Filled.Tune, "appearance" to Icons.Filled.Palette)

@Composable
fun SettingsScreen(data: AppData, onBack: () -> Unit) {
    val palette = Theme.palette
    val sfx = LocalSfx.current
    var section by rememberSaveable { mutableStateOf("general") }
    Screen(t("settings.title"), onBack) {
        Row(Modifier.weight(1f).fillMaxWidth().padding(top = 12.dp)) {
            Column(Modifier.width(RAIL_WIDTH), horizontalAlignment = Alignment.CenterHorizontally) {
                for ((name, icon) in SECTIONS) {
                    RailItem(icon, name == section) {
                        sfx("click")
                        section = name
                    }
                }
            }
            Box(Modifier.width(1.dp).fillMaxHeight().background(palette.border))
            Column(
                Modifier.weight(1f).padding(horizontal = PAGE_PADDING).verticalScroll(rememberScrollState())
                    .padding(bottom = 16.dp),
                verticalArrangement = Arrangement.spacedBy(Dimens.SETUP_GAP * 2),
            ) {
                if (section == "appearance") Appearance(data) else General(data)
            }
        }
    }
}

@Composable
private fun RailItem(icon: ImageVector, selected: Boolean, onClick: () -> Unit) {
    val palette = Theme.palette
    PressableBox(onClick, Modifier.size(RAIL_WIDTH), sink = false, ripple = false, sfx = null) {
        Box(
            Modifier.size(48.dp, 32.dp).clip(RoundedCornerShape(16.dp))
                .background(if (selected) palette.primary else Color.Transparent),
            contentAlignment = Alignment.Center,
        ) {
            Icon(icon, null, tint = if (selected) palette.onPrimary else palette.textPrimary)
        }
    }
}

@Composable
private fun Section(title: String, content: @Composable () -> Unit) {
    Column(Modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(6.dp)) {
        InkText(title, Dimens.SUBTITLE_SIZE, Modifier.fillMaxWidth(), textAlign = TextAlign.Center)
        content()
    }
}

/** Options sharing a row's width equally: three to a row when there are three, else two. */
@Composable
private fun <T> Options(items: List<T>, content: @Composable (T, Modifier) -> Unit) {
    val perRow = if (items.size == 3) 3 else 2
    Column(verticalArrangement = Arrangement.spacedBy(SETTINGS_GAP)) {
        for (row in items.chunked(perRow)) {
            Row(horizontalArrangement = Arrangement.spacedBy(SETTINGS_GAP)) {
                for (item in row) content(item, Modifier.weight(1f))
            }
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)  // the slider's own thumb and track
@Composable
private fun General(data: AppData) {
    val palette = Theme.palette
    val sfx = LocalSfx.current
    val scope = rememberCoroutineScope()
    val preferences by data.preferences.values.collectAsState()
    var volume by remember { mutableFloatStateOf((preferences.sfxVolume * 100).toFloat()) }
    var asking by remember { mutableStateOf(false) }
    var deleted by remember { mutableStateOf(false) }

    Section(t("settings.language")) { LanguagePicker(LocalLanguage.current) { code ->
        sfx("click")
        scope.launch { data.preferences.setLanguage(code) }
    } }
    Section(t("settings.sound")) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Icon(Icons.AutoMirrored.Filled.VolumeUp, null, tint = palette.textPrimary)
            Slider(
                value = volume,
                onValueChange = { volume = (it / 5).roundToInt() * 5f },
                onValueChangeFinished = {
                    scope.launch {
                        data.preferences.setSfxVolume(volume / 100.0)
                        sfx("confirmation")  // a sample at the new volume
                    }
                },
                modifier = Modifier.weight(1f).padding(horizontal = 8.dp),
                valueRange = 0f..100f,
                thumb = { Box(Modifier.size(20.dp).clip(CircleShape).background(palette.primary)) },
                track = { state ->
                    val share = (state.value - state.valueRange.start) / (state.valueRange.endInclusive - state.valueRange.start)
                    Box(Modifier.fillMaxWidth().height(4.dp).clip(CircleShape).background(palette.track)) {
                        Box(Modifier.fillMaxWidth(share).height(4.dp).clip(CircleShape).background(palette.primary))
                    }
                },
            )
            InkText("${volume.roundToInt()}%", Dimens.LABEL_SIZE, role = FontRole.NUMBER)
        }
    }
    Section(t("settings.colorblind")) {
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(10.dp, Alignment.CenterHorizontally),
            verticalAlignment = Alignment.CenterVertically) {
            InkText(t("settings.off"), Dimens.LABEL_SIZE)
            Switch(
                checked = preferences.colorblind,
                onCheckedChange = { on -> sfx("click"); scope.launch { data.preferences.setColorblind(on) } },
                colors = SwitchDefaults.colors(checkedTrackColor = palette.correct),
            )
            InkText(t("settings.on"), Dimens.LABEL_SIZE)
        }
    }
    Section(t("settings.speed")) {
        Options(Preferences.FEEDBACK_SPEEDS.keys.toList()) { label, modifier ->
            OptionButton(t("speed.${label.lowercase()}"), { scope.launch { data.preferences.setFeedbackSpeed(label) } },
                modifier.alpha(if (label == preferences.feedbackSpeed) 1f else palette.faded))
        }
    }
    Section(t("settings.records")) {
        Column(Modifier.fillMaxWidth(), horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.spacedBy(8.dp)) {
            StyledButton(t("settings.delete"), { asking = true }, fill = palette.wrong, width = null)
            if (deleted) InkText(t("settings.deleted"), Dimens.HINT_SIZE)
        }
    }
    if (asking) {
        AlertDialog(
            onDismissRequest = {},
            title = { Text(t("settings.dialog_title")) },
            text = { Text(t("settings.dialog_text")) },
            dismissButton = { TextButton({ sfx("click"); asking = false }) { Text(t("settings.cancel")) } },
            confirmButton = {
                TextButton({
                    sfx("click")
                    scope.launch {
                        coroutineScope {
                            listOf(
                                async { data.records.clear() }, async { data.progress.clear() },
                                async { data.mistakes.clear() }, async { data.daily.clear() }, async { data.guess.clear() },
                            ).awaitAll()
                        }
                        asking = false
                        deleted = true
                    }
                }) { Text(t("settings.confirm_delete")) }
            },
        )
    }
}

@Composable
private fun LanguagePicker(current: String, onPick: (String) -> Unit) {
    val palette = Theme.palette
    var open by remember { mutableStateOf(false) }
    Box {
        PressableBox(
            onClick = { open = true },
            modifier = Modifier.fillMaxWidth().height(Dimens.BUTTON_HEIGHT),
            fill = palette.primary,
            border = BorderStroke(1.dp, palette.border),
            sink = false,
            sfx = null,
        ) {
            Row(Modifier.fillMaxWidth().padding(horizontal = 12.dp), verticalAlignment = Alignment.CenterVertically) {
                Text(LANGUAGES[current] ?: current, Modifier.weight(1f), color = palette.onPrimary, fontSize = Dimens.LABEL_SIZE,
                    fontFamily = Theme.current.fonts.family(FontRole.TITLE))
                Icon(Icons.Filled.ArrowDropDown, null, tint = palette.onPrimary)
            }
        }
        DropdownMenu(open, { open = false }, containerColor = palette.primary) {
            for ((code, name) in LANGUAGES) {
                DropdownMenuItem(
                    text = {
                        Text(name, color = palette.onPrimary, fontSize = Dimens.LABEL_SIZE, fontWeight = FontWeight.Bold,
                            fontFamily = Theme.current.fonts.family(FontRole.TITLE))
                    },
                    onClick = {
                        open = false
                        if (code != current) onPick(code)
                    },
                )
            }
        }
    }
}

@Composable
private fun Appearance(data: AppData) {
    val palette = Theme.palette
    val sfx = LocalSfx.current
    val scope = rememberCoroutineScope()
    val current = Theme.current.name
    fun pick(name: String) {
        if (name != current) scope.launch { data.preferences.setTheme(name) }
    }
    val preferences by data.preferences.values.collectAsState()

    Section(t("settings.style")) {
        Options(ThemeNames.STYLES) { style, modifier ->
            StyleCard(style, brightnessOf(current), style == styleOf(current), modifier) {
                sfx("click")
                pick(themeFor(style, brightnessOf(current)))
            }
        }
    }
    Section(t("settings.brightness")) {
        Options(ThemeNames.BRIGHTNESSES) { brightness, modifier ->
            OptionButton(t("brightness.$brightness"), { pick(themeFor(styleOf(current), brightness)) },
                modifier.alpha(if (brightness == brightnessOf(current)) 1f else palette.faded))
        }
    }
    Section(t("settings.layout")) {
        Options(Preferences.LAYOUTS) { layout, modifier ->
            OptionButton(t("layout.$layout"), { scope.launch { data.preferences.setLayout(layout) } },
                modifier.alpha(if (layout == preferences.layout) 1f else palette.faded))
        }
    }
}

/** A preview in the current brightness: the background, the primary color and the name in its font. */
@Composable
private fun StyleCard(style: String, brightness: String, chosen: Boolean, modifier: Modifier, onClick: () -> Unit) {
    val palette = Theme.palette
    val name = resolveTheme(themeFor(style, brightness))
    val colors = THEMES.getValue(name)
    val assets = LocalContext.current.assets
    val fonts = remember(style) { themeFonts(style, assets) }
    val shape = RoundedCornerShape(Dimens.CORNER_RADIUS)
    PressableBox(
        onClick = onClick,
        modifier = modifier.height(STYLE_CARD_HEIGHT),
        shape = shape,
        sink = false,
        sfx = null,
    ) {
        Image(assetImage(colors.background), null, Modifier.fillMaxSize(), contentScale = ContentScale.Crop)
        Column(horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.spacedBy(10.dp)) {
            Text(t("style.$style"), color = colors.textPrimary, fontSize = Dimens.LABEL_SIZE,
                fontFamily = fonts.family(FontRole.TITLE), fontWeight = FontWeight.Bold)
            Box(Modifier.size(64.dp, 20.dp).clip(RoundedCornerShape(50)).background(colors.primary))
        }
        Box(Modifier.matchParentSize().border(if (chosen) 4.dp else 1.dp, if (chosen) palette.accent else palette.border, shape))
    }
}
