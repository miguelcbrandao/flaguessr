package com.flaguessr.ui.setup

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxScope
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.RowScope
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.offset
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.automirrored.filled.ArrowForward
import androidx.compose.material.icons.filled.AllInclusive
import androidx.compose.material.icons.filled.Check
import androidx.compose.material.icons.filled.EmojiEvents
import androidx.compose.material.icons.filled.Favorite
import androidx.compose.material.icons.filled.Flag
import androidx.compose.material.icons.filled.Timer
import androidx.compose.material3.Icon
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.drawWithContent
import androidx.compose.ui.graphics.BlendMode
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.CompositingStrategy
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.TextUnit
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.flaguessr.core.CHOICES_COUNT
import com.flaguessr.core.Country
import com.flaguessr.core.FLAG_COUNT_OPTIONS
import com.flaguessr.core.GameSettings
import com.flaguessr.core.REGION_NAMES
import com.flaguessr.core.Rush
import com.flaguessr.core.TIER_NAMES
import com.flaguessr.core.regionLabel
import com.flaguessr.core.startingLives
import com.flaguessr.core.tierLabel
import com.flaguessr.data.AppData
import com.flaguessr.ui.LocalI18n
import com.flaguessr.ui.components.InkText
import com.flaguessr.ui.components.LocalSfx
import com.flaguessr.ui.components.NumberText
import com.flaguessr.ui.components.Pill
import com.flaguessr.ui.components.PressableBox
import com.flaguessr.ui.components.Screen
import com.flaguessr.ui.components.solidShadow
import com.flaguessr.ui.t
import com.flaguessr.ui.theme.FontRole
import com.flaguessr.ui.theme.Theme
import com.flaguessr.ui.theme.assetImage

private val REGIONS = listOf(null) + REGION_NAMES
private val CARD_FLAGS = mapOf(
    null to listOf("br", "jp"), "Africa" to listOf("ke", "za"), "Americas" to listOf("ca", "mx"),
    "Asia" to listOf("kr", "cn"), "Europe" to listOf("gb", "ch"), "Oceania" to listOf("au", "pg"),
)
private val COUNT_WEIGHTS = mapOf(10 to 20f, 20 to 20f, 50 to 20f, null to 27f)  // "All" gets 1.35 parts
private val SIDE = 20.dp
private val GAP = 8.dp
private val REGION_HEIGHT = 50.dp
private val SEGMENTED_HEIGHT = 44.dp
private val FLAG_W = 28.dp
private val FLAG_H = 20.dp
private val FLAG_OVERLAP = 7.dp
private val FADE_HEIGHT = 28.dp
private const val DISABLED_OPACITY = 0.3f

@Composable
fun SetupScreen(
    state: SetupState,
    countries: List<Country>,
    data: AppData,
    onBack: () -> Unit,
    onPlay: (GameSettings) -> Unit,
) {
    val records by data.records.records.collectAsState()
    val palette = Theme.palette
    val sfx = LocalSfx.current
    val mode = state.mode
    val noun = t("noun.$mode")
    val size = state.poolSize(countries)

    Screen {
        Column(
            Modifier.weight(1f).fillMaxWidth().padding(horizontal = SIDE),
            verticalArrangement = Arrangement.spacedBy(12.dp),
        ) {
            Row(
                Modifier.padding(top = 8.dp),
                horizontalArrangement = Arrangement.spacedBy(14.dp),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Card(onBack, Modifier.size(42.dp), 42.dp, 14.dp, 3.dp, palette.surface) {
                    Icon(Icons.AutoMirrored.Filled.ArrowBack, null, Modifier.size(22.dp), tint = palette.icon)
                }
                Label(t("mode.$mode"), 26.sp, Modifier.weight(1f))
            }
            Column(
                Modifier.weight(1f).fadingBottom().verticalScroll(rememberScrollState()),
                verticalArrangement = Arrangement.spacedBy(10.dp),
            ) {
                StyleSwitch(state)
                Spacer(Modifier.height(4.dp))
                Label(t("setup.continent"), 17.sp)
                for (row in REGIONS.chunked(2)) {
                    Row(horizontalArrangement = Arrangement.spacedBy(GAP)) {
                        for (region in row) RegionCard(state, region, countries, noun)
                    }
                }
                Spacer(Modifier.height(6.dp))
                Label(t("setup.rules"), 17.sp)
                Rules(state, countries, size)
                Spacer(Modifier.height(FADE_HEIGHT))
            }
            Column(Modifier.padding(top = 4.dp, bottom = 12.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                val best = records[state.settings().recordKey]
                if (best != null && best > 0) Trophy(best)
                Card(
                    { sfx("bong"); onPlay(state.settings()) }, Modifier.fillMaxWidth(), 56.dp, 16.dp, 4.dp,
                    palette.cta, shadowColor = palette.ctaShadow, border = false, sfx = null,
                ) {
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalAlignment = Alignment.CenterVertically) {
                        val text = if (state.rush) t("setup.play_rush", "n" to state.duration)
                        else t("setup.play", "count" to (state.count ?: size), "noun" to noun)
                        Label(text, 20.sp, Modifier.weight(1f, fill = false), palette.onCta)
                        Icon(Icons.AutoMirrored.Filled.ArrowForward, null, Modifier.size(22.dp), tint = palette.onCta)
                    }
                }
            }
        }
    }
}

/** Only the alpha matters: the list fades into the real background, no strip. */
private fun Modifier.fadingBottom(): Modifier =
    graphicsLayer(compositingStrategy = CompositingStrategy.Offscreen).drawWithContent {
        drawContent()
        drawRect(
            Brush.verticalGradient(0f to Color.Black, 0.93f to Color.Black, 1f to Color.Transparent),
            blendMode = BlendMode.DstIn,
        )
    }

/** One line, bold in Modern, cut with "…" when too long. */
@Composable
private fun Label(
    text: String, size: TextUnit, modifier: Modifier = Modifier, color: Color? = null,
    role: FontRole = FontRole.TITLE,
) = InkText(text, size, modifier, color, bold = Theme.isModern, role = role, maxLines = 1, overflow = TextOverflow.Ellipsis)

/** A card with a solid shadow that sinks when pressed, in every style. */
@Composable
private fun Card(
    onClick: () -> Unit,
    modifier: Modifier,
    height: Dp,
    radius: Dp,
    depth: Dp,
    fill: Color,
    shadowColor: Color? = null,
    border: Boolean = true,
    enabled: Boolean = true,
    sfx: String? = "click",
    content: @Composable BoxScope.() -> Unit,
) {
    val cardBorder = Theme.palette.cardBorder
    PressableBox(
        onClick = onClick,
        modifier = modifier.height(height).alpha(if (enabled) 1f else DISABLED_OPACITY),
        shape = RoundedCornerShape(radius),
        fill = fill,
        border = if (border && cardBorder != null) BorderStroke(2.dp, cardBorder) else null,
        shadowDepth = depth,
        shadowColor = shadowColor,
        alwaysSink = true,
        enabled = enabled,
        sfx = sfx,
        content = content,
    )
}

@Composable
private fun RowScope.RegionCard(state: SetupState, region: String?, countries: List<Country>, noun: String) {
    val palette = Theme.palette
    val size = state.poolSize(countries, region)
    val picked = region == state.region
    val ink = if (picked) palette.onPrimary else palette.textPrimary
    val muted = if (picked) palette.onPrimary else palette.textMuted
    Card(
        { state.pickRegion(region, countries) }, Modifier.weight(1f), REGION_HEIGHT, 16.dp, 3.dp,
        if (picked) palette.primary else palette.surface, enabled = size >= CHOICES_COUNT,
    ) {
        Row(
            Modifier.fillMaxWidth().padding(horizontal = 10.dp),
            horizontalArrangement = Arrangement.spacedBy(10.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            FlagPair(region)
            Column(Modifier.weight(1f), verticalArrangement = Arrangement.Center) {
                Label(regionLabel(LocalI18n.current, region), 16.sp, color = ink)
                Label(t("setup.card_count", "count" to size, "noun" to noun), 12.sp, color = muted, role = FontRole.SMALL)
            }
        }
    }
}

@Composable
private fun FlagPair(region: String?) {
    val palette = Theme.palette
    val step = FLAG_W - FLAG_OVERLAP
    Box(Modifier.size(FLAG_W + step, FLAG_H)) {
        CARD_FLAGS.getValue(region).forEachIndexed { i, code ->
            val shape = RoundedCornerShape(4.dp)
            Image(
                assetImage("flags/$code.png"), null,
                Modifier.offset(x = step * i).size(FLAG_W, FLAG_H).clip(shape).border(1.dp, palette.surface, shape),
                contentScale = ContentScale.Crop,
            )
        }
    }
}

@Composable
private fun Rules(state: SetupState, countries: List<Country>, size: Int) {
    val palette = Theme.palette
    val sfx = LocalSfx.current
    val shape = RoundedCornerShape(20.dp)
    var box = Modifier.fillMaxWidth().solidShadow(4.dp, palette.shadow, shape).clip(shape).background(palette.surface, shape)
    palette.cardBorder?.let { box = box.border(2.dp, it, shape) }
    Column(box.padding(12.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
        Block(t("setup.difficulty"), t("setup.pick_any")) {
            Row(horizontalArrangement = Arrangement.spacedBy(GAP)) {
                for (tier in TIER_NAMES.keys) {
                    TierButton(tier, tier in state.tiers) {
                        if (state.toggleTier(tier, countries)) sfx("select")
                    }
                }
            }
        }
        if (state.rush) {
            Block(t("setup.duration"), t("setup.rush_note")) {
                Segmented {
                    for (seconds in Rush.DURATIONS) {
                        Segment(seconds == state.duration, { state.duration = seconds }) { ink ->
                            NumberText("${seconds}s", 16.sp, color = ink)
                        }
                    }
                }
            }
        } else {
            Block(t("setup.lives")) {
                Segmented {
                    for (unlimited in listOf(false, true)) {
                        val picked = unlimited == state.unlimitedLives
                        Segment(picked, { state.unlimitedLives = unlimited }) { ink ->
                            if (unlimited) IconLabel(Icons.Filled.AllInclusive, ink, t("setup.no_limit"), ink)
                            else IconLabel(Icons.Filled.Favorite, if (picked) ink else palette.heart,
                                t("setup.lives_count", "count" to startingLives(state.count)), ink)
                        }
                    }
                }
            }
            Block(t("count_question.${state.mode}")) {
                Segmented {
                    for (count in FLAG_COUNT_OPTIONS) {
                        val enabled = count == null || count < size
                        Segment(count == state.count, { state.pickCount(count) }, COUNT_WEIGHTS.getValue(count), enabled) { ink ->
                            if (count == null) {
                                Column(horizontalAlignment = Alignment.CenterHorizontally) {
                                    Label(t("count_all.${state.mode}"), 14.sp, color = ink)
                                    NumberText(size.toString(), 10.sp, color = ink, bold = false)
                                }
                            } else {
                                NumberText(count.toString(), 16.sp, color = ink)
                            }
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun Block(title: String, note: String? = null, content: @Composable () -> Unit) {
    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.CenterVertically) {
            Label(title, 15.sp)
            if (note != null) Label(note, 12.sp, Modifier.padding(start = 8.dp), Theme.palette.textMuted, FontRole.SMALL)
        }
        content()
    }
}

@Composable
private fun RowScope.TierButton(tier: Int, picked: Boolean, onClick: () -> Unit) {
    val palette = Theme.palette
    val dotColor = palette.difficulty[tier - 1]
    PressableBox(
        onClick = onClick,
        modifier = Modifier.weight(1f).height(44.dp),
        shape = RoundedCornerShape(14.dp),
        fill = if (picked) palette.selectionSoft else null,
        border = BorderStroke(2.dp, if (picked) palette.primary else palette.track),
        sink = false,
        ripple = false,
        sfx = null,
    ) {
        Row(
            Modifier.padding(horizontal = 4.dp),
            horizontalArrangement = Arrangement.spacedBy(6.dp, Alignment.CenterHorizontally),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            var dot = Modifier.size(18.dp).clip(CircleShape)
            dot = if (picked) dot.background(dotColor) else dot.border(2.dp, dotColor, CircleShape)
            Box(dot, contentAlignment = Alignment.Center) {
                if (picked) Icon(Icons.Filled.Check, null, Modifier.size(12.dp), tint = palette.onPrimary)
            }
            Label(tierLabel(LocalI18n.current, tier), 15.sp, Modifier.weight(1f, fill = false))
        }
    }
}

@Composable
private fun StyleSwitch(state: SetupState) {
    Segmented {
        for (rush in listOf(false, true)) {
            Segment(rush == state.rush, { state.rush = rush }) { ink ->
                IconLabel(if (rush) Icons.Filled.Timer else Icons.Filled.Flag, ink,
                    t(if (rush) "setup.rush" else "setup.classic"), ink)
            }
        }
    }
}

@Composable
private fun IconLabel(icon: ImageVector, iconColor: Color, text: String, ink: Color) {
    Row(
        Modifier.padding(horizontal = 4.dp),
        horizontalArrangement = Arrangement.spacedBy(6.dp, Alignment.CenterHorizontally),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Icon(icon, null, Modifier.size(18.dp), tint = iconColor)
        Label(text, 15.sp, Modifier.weight(1f, fill = false), ink)
    }
}

/** The setup's own selector: a track with rounded items, the same in both styles. */
@Composable
private fun Segmented(content: @Composable RowScope.() -> Unit) {
    val shape = RoundedCornerShape(14.dp)
    Row(
        Modifier.fillMaxWidth().height(SEGMENTED_HEIGHT).clip(shape).background(Theme.palette.track, shape).padding(4.dp),
        horizontalArrangement = Arrangement.spacedBy(4.dp),
        content = content,
    )
}

@Composable
private fun RowScope.Segment(
    picked: Boolean,
    onClick: () -> Unit,
    weight: Float = 1f,
    enabled: Boolean = true,
    content: @Composable (Color) -> Unit,
) {
    val palette = Theme.palette
    PressableBox(
        onClick = onClick,
        modifier = Modifier.weight(weight).fillMaxHeight().alpha(if (enabled) 1f else DISABLED_OPACITY),
        shape = RoundedCornerShape(10.dp),
        fill = if (picked) palette.primary else null,
        sink = false,
        ripple = false,
        enabled = enabled,
    ) { content(if (picked) palette.onPrimary else palette.textPrimary) }
}

@Composable
private fun Trophy(best: Int) {
    val palette = Theme.palette
    Box(Modifier.fillMaxWidth(), contentAlignment = Alignment.Center) {
        Row(
            Modifier.clip(Pill).background(palette.goldSoft, Pill).border(1.5.dp, palette.trophy, Pill)
                .padding(horizontal = 14.dp, vertical = 4.dp),
            horizontalArrangement = Arrangement.spacedBy(6.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Icon(Icons.Filled.EmojiEvents, null, Modifier.size(18.dp), tint = palette.trophy)
            NumberText(best.toString(), 18.sp, color = palette.textPrimary)
        }
    }
}
