package com.flaguessr.ui.home

import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.EaseIn
import androidx.compose.animation.core.tween
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.BarChart
import androidx.compose.material.icons.filled.ChevronRight
import androidx.compose.material.icons.filled.EmojiEvents
import androidx.compose.material.icons.filled.Replay
import androidx.compose.material.icons.filled.Settings
import androidx.compose.material3.Icon
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.draw.clip
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.flaguessr.core.GUESS
import com.flaguessr.core.MODES
import com.flaguessr.core.bestOfMode
import com.flaguessr.data.AppData
import com.flaguessr.ui.components.InkText
import com.flaguessr.ui.daily.DailyCard
import com.flaguessr.ui.components.NumberText
import com.flaguessr.ui.components.Pill
import com.flaguessr.ui.components.PressableBox
import com.flaguessr.ui.components.Screen
import com.flaguessr.ui.components.SectionTitle
import com.flaguessr.ui.components.TopIconButton
import com.flaguessr.ui.components.solidShadow
import com.flaguessr.ui.t
import com.flaguessr.ui.theme.Dimens
import com.flaguessr.ui.theme.Theme
import com.flaguessr.ui.theme.assetImage

private val MODE_FLAGS = mapOf(
    "flags" to "flags/fr.png", "capitals" to "flags/it.png", "match" to "flags/mx.png", GUESS to "flags/jp.png",
)

/** Faded in once per app start, like the Flet app's first screen. */
private var fadedIn = false

@Composable
fun HomeScreen(
    data: AppData,
    onMode: (String) -> Unit,
    onPractice: () -> Unit,
    onDaily: () -> Unit,
    onGuess: () -> Unit,
    onProgress: () -> Unit,
    onSettings: () -> Unit,
) {
    val records by data.records.records.collectAsState()
    val guess by data.guess.state.collectAsState()
    val codes by data.mistakes.codes.collectAsState()
    val mistakes = codes.values.sumOf { it.size }
    val fade = remember { Animatable(if (fadedIn) 1f else 0f) }
    LaunchedEffect(Unit) {
        fadedIn = true
        fade.animateTo(1f, tween(Dimens.FADE_IN_MS, easing = EaseIn))
    }
    Screen {
        Column(Modifier.weight(1f).width(Dimens.CONTENT_WIDTH).padding(top = 14.dp).alpha(fade.value)) {
            Column(Modifier.weight(1f).verticalScroll(rememberScrollState())) {
                Header(onProgress, onSettings)
                Spacer(Modifier.height(14.dp))
                DailyCard(data, onDaily)
                Spacer(Modifier.height(26.dp))
                SectionTitle(t("home.modes"))
                Spacer(Modifier.height(12.dp))
                Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
                    for (mode in MODES) {
                        val best = bestOfMode(records, mode)
                        ModeCard(mode, best?.takeIf { it > 0 }?.let { t("game.best", "best" to it) }) { onMode(mode) }
                    }
                    val streak = guess.streak.best
                    ModeCard(GUESS, streak.takeIf { it > 0 }?.let { t("guess.best", "n" to it) }, onGuess)
                }
            }
            Box(Modifier.fillMaxWidth().padding(top = 16.dp, bottom = 28.dp), contentAlignment = Alignment.Center) {
                if (mistakes > 0) PracticePill(mistakes, onPractice)
                else InkText(t("home.no_mistakes"), Dimens.HINT_SIZE, color = Theme.palette.textMuted)
            }
        }
    }
}

@Composable
private fun Header(onProgress: () -> Unit, onSettings: () -> Unit) {
    val modern = Theme.isModern
    val palette = Theme.palette
    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.CenterVertically) {
        Row(horizontalArrangement = Arrangement.spacedBy(10.dp), verticalAlignment = Alignment.CenterVertically) {
            val shape = RoundedCornerShape(if (modern) 12.dp else 10.dp)
            var icon = Modifier.size(40.dp)
            if (modern) icon = icon.solidShadow(3.dp, palette.shadow, shape)
            icon = icon.clip(shape)
            if (!modern) icon = icon.border(2.dp, palette.border, shape)
            Image(assetImage("icon.png"), null, icon, contentScale = ContentScale.Crop)
            InkText("Flaguessr", 36.sp, bold = true)
        }
        Row {
            TopIconButton(Icons.Filled.BarChart, onProgress, description = t("home.progress"))
            if (modern) Spacer(Modifier.width(8.dp))
            TopIconButton(Icons.Filled.Settings, onSettings, description = t("home.settings"))
        }
    }
}

@Composable
private fun ModeCard(mode: String, best: String?, onClick: () -> Unit) {
    val palette = Theme.palette
    val modern = Theme.isModern
    val shape = RoundedCornerShape(if (modern) 20.dp else Dimens.CORNER_RADIUS)
    PressableBox(
        onClick = onClick,
        modifier = Modifier.fillMaxWidth(),
        shape = shape,
        fill = palette.surface,
        border = if (modern) null else BorderStroke(2.dp, palette.border),
        shadowDepth = if (modern) 4.dp else 3.dp,
        alwaysSink = true,
    ) {
        Row(
            Modifier.padding(horizontal = if (modern) 12.dp else 14.dp, vertical = 10.dp),
            horizontalArrangement = Arrangement.spacedBy(14.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            if (modern) {
                val (color, soft) = palette.modeColors.getValue(mode)
                Box(Modifier.size(64.dp, 50.dp).clip(RoundedCornerShape(14.dp)).background(soft).padding(8.dp)) {
                    Image(assetImage(MODE_FLAGS.getValue(mode)), null, Modifier.clip(RoundedCornerShape(4.dp)),
                        contentScale = ContentScale.Crop)
                }
                ModeLines(mode, best, Modifier.weight(1f))
                Box(Modifier.size(36.dp).clip(RoundedCornerShape(12.dp)).background(color), contentAlignment = Alignment.Center) {
                    Icon(Icons.Filled.ChevronRight, null, Modifier.size(24.dp), tint = palette.onPrimary)
                }
            } else {
                val flagShape = RoundedCornerShape(6.dp)
                Image(assetImage(MODE_FLAGS.getValue(mode)), null,
                    Modifier.size(52.dp, 38.dp).clip(flagShape).border(2.dp, palette.border, flagShape),
                    contentScale = ContentScale.Crop)
                ModeLines(mode, best, Modifier.weight(1f))
                Icon(Icons.Filled.ChevronRight, null, Modifier.size(26.dp), tint = palette.textPrimary)
            }
        }
    }
}

@Composable
private fun ModeLines(mode: String, best: String?, modifier: Modifier) {
    val palette = Theme.palette
    val modern = Theme.isModern
    Column(modifier) {
        InkText(t("mode.$mode"), 22.sp, bold = modern)
        if (best != null) {
            Row(horizontalArrangement = Arrangement.spacedBy(4.dp), verticalAlignment = Alignment.CenterVertically) {
                Icon(Icons.Filled.EmojiEvents, null, Modifier.size(15.dp), tint = if (modern) palette.gold else palette.textMuted)
                NumberText(best, 13.sp, color = palette.textMuted, bold = modern)
            }
        }
    }
}

@Composable
private fun PracticePill(count: Int, onClick: () -> Unit) {
    val palette = Theme.palette
    val modern = Theme.isModern
    PressableBox(
        onClick = onClick,
        shape = Pill,
        fill = if (modern) palette.goldSoft else null,
        border = if (modern) null else BorderStroke(2.dp, palette.textMuted),
        shadowDepth = if (modern) 3.dp else 0.dp,
        shadowColor = palette.goldShadow,
        alwaysSink = true,
        sfx = "bong",
    ) {
        Row(
            Modifier.padding(horizontal = if (modern) 20.dp else 18.dp, vertical = if (modern) 12.dp else 10.dp),
            horizontalArrangement = Arrangement.spacedBy(8.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Icon(Icons.Filled.Replay, null, Modifier.size(22.dp), tint = palette.textPrimary)
            InkText(t("home.practice", "count" to count), 18.sp, bold = modern)
        }
    }
}
