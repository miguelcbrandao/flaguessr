package com.flaguessr.ui.progress

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.flaguessr.core.Country
import com.flaguessr.core.GUESS
import com.flaguessr.core.MODES
import com.flaguessr.core.REGION_NAMES
import com.flaguessr.core.regionLabel
import com.flaguessr.core.regionProgress
import com.flaguessr.data.AppData
import com.flaguessr.ui.LocalI18n
import com.flaguessr.ui.components.InkText
import com.flaguessr.ui.components.NumberText
import com.flaguessr.ui.components.Panel
import com.flaguessr.ui.components.Pill
import com.flaguessr.ui.components.Screen
import com.flaguessr.ui.components.Segment
import com.flaguessr.ui.components.Segmented
import com.flaguessr.ui.components.solidShadow
import com.flaguessr.ui.t
import com.flaguessr.ui.theme.Dimens
import com.flaguessr.ui.theme.Theme
import kotlin.math.round

private val RING_SIZE = 86.dp
private val RING_STROKE = 11.dp
private val BAR_HEIGHT = 8.dp

/** Flags guessed right at least once, per mode, for the world and each continent. */
@Composable
fun ProgressScreen(data: AppData, pools: Map<String, List<Country>>, onBack: () -> Unit) {
    val codes by data.progress.codes.collectAsState()
    var mode by rememberSaveable { mutableStateOf("flags") }
    val counts = regionProgress(pools.getValue(mode), codes.getValue(mode))
    Screen(t("progress.title"), onBack) {
        Column(
            Modifier.weight(1f).width(Dimens.CONTENT_WIDTH).verticalScroll(rememberScrollState()).padding(bottom = 16.dp),
            verticalArrangement = Arrangement.spacedBy(14.dp),
        ) {
            Segmented(42.dp, Modifier.fillMaxWidth()) {
                for (option in MODES + GUESS) {
                    val label = t("mode.$option")
                    Segment(option == mode, { mode = option }, weight = label.length.toFloat()) { ink ->
                        InkText(label, 16.sp, color = ink, bold = Theme.isModern, maxLines = 1, overflow = TextOverflow.Clip)
                    }
                }
            }
            val (known, total) = counts.getValue(null)
            World(known, total)
            Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                for (region in REGION_NAMES) {
                    val (k, n) = counts.getValue(region)
                    RegionRow(region, k, n)
                }
            }
        }
    }
}

private fun share(known: Int, total: Int): Float = if (total > 0) known.toFloat() / total else 0f

/** Rounded half to even, like Python's round(). */
private fun percent(known: Int, total: Int): Int = if (total > 0) round(known.toDouble() / total * 100).toInt() else 0

@Composable
private fun World(known: Int, total: Int) {
    val palette = Theme.palette
    val modern = Theme.isModern
    val share = share(known, total)
    val light = palette.onPrimary
    Panel(Modifier.fillMaxWidth(), fill = if (modern) null else palette.elevated, shadowDepth = 0.dp) {
        Row(horizontalArrangement = Arrangement.spacedBy(18.dp), verticalAlignment = Alignment.CenterVertically) {
            Box(Modifier.size(RING_SIZE), contentAlignment = Alignment.Center) {
                if (modern) {
                    Ring(1f, Brush.linearGradient(listOf(palette.track, palette.track)), StrokeCap.Butt)
                    Ring(share, highlightBrush(), StrokeCap.Round)
                } else {
                    Ring(1f, Brush.linearGradient(listOf(palette.primary, palette.primary)), StrokeCap.Butt)
                    Ring(share, Brush.linearGradient(listOf(palette.gold, palette.gold)), StrokeCap.Butt)
                }
                NumberText("${percent(known, total)}%", 20.sp, color = if (modern) null else light)
            }
            Column {
                InkText(regionLabel(LocalI18n.current, null), 26.sp, color = if (modern) null else light, bold = modern)
                NumberText("$known/$total", 15.sp, color = if (modern) palette.textMuted else light.copy(alpha = 0.8f), bold = false)
            }
        }
    }
}

@Composable
private fun highlightBrush(): Brush = Brush.linearGradient(listOf(Theme.palette.highlightStart, Theme.palette.highlightEnd))

/** A circle drawn from the top, clockwise, `share` of the way round. */
@Composable
private fun Ring(share: Float, brush: Brush, cap: StrokeCap) {
    if (share <= 0f) return
    Canvas(Modifier.fillMaxSize()) {
        val stroke = RING_STROKE.toPx()
        val inset = stroke / 2
        drawArc(
            brush, -90f, 360f * share, useCenter = false,
            topLeft = Offset(inset, inset), size = Size(size.width - stroke, size.height - stroke),
            style = Stroke(stroke, cap = cap),
        )
    }
}

@Composable
private fun RegionRow(region: String, known: Int, total: Int) {
    val palette = Theme.palette
    val modern = Theme.isModern
    val share = share(known, total)
    val shape = RoundedCornerShape(if (modern) 16.dp else 12.dp)
    var box = Modifier.fillMaxWidth()
    if (modern) box = box.solidShadow(3.dp, palette.shadow, shape)
    box = box.clip(shape).background(if (modern) palette.surface else palette.surface.copy(alpha = Dimens.CHIP_OPACITY), shape)
    if (!modern) box = box.border(1.5.dp, palette.border, shape)
    Column(box.padding(horizontal = 14.dp, vertical = 10.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.CenterVertically) {
            InkText(regionLabel(LocalI18n.current, region), 19.sp, bold = modern)
            NumberText("$known/$total  ${percent(known, total)}%", 14.sp, bold = false)
        }
        Box(Modifier.fillMaxWidth().height(BAR_HEIGHT).clip(Pill).background(palette.track)) {
            if (share > 0f) {
                Box(Modifier.fillMaxWidth(share).height(BAR_HEIGHT).clip(Pill).background(palette.regionColors.getValue(region)))
            }
        }
    }
}
