package com.flaguessr.ui.components

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxScope
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.RowScope
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.RectangleShape
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import com.flaguessr.ui.theme.Dimens
import com.flaguessr.ui.theme.Theme

@Composable
fun Panel(
    modifier: Modifier = Modifier,
    fill: Color? = null,
    padding: PaddingValues = PaddingValues(18.dp),
    radius: Dp = 16.dp,
    shadowDepth: Dp = 4.dp,
    border: Boolean = true,
    gradient: Boolean = false,
    content: @Composable BoxScope.() -> Unit,
) {
    val theme = Theme.current
    val palette = theme.palette
    if (theme.isModern) {
        val shape = RoundedCornerShape(Dimens.BIG_RADIUS)
        val box = modifier.solidShadow(6.dp, if (gradient) palette.primaryShadow else palette.shadow, shape).clip(shape)
        Box(
            (if (gradient) box.background(highlightGradient(), shape) else box.background(fill ?: palette.surface, shape))
                .padding(padding),
            content = content,
        )
        return
    }
    val shape = RoundedCornerShape(radius)
    var box = modifier.solidShadow(shadowDepth, palette.shadow, shape).clip(shape).background(fill ?: palette.surface, shape)
    if (border) box = box.border(2.dp, palette.border, shape)
    Box(box.padding(padding), content = content)
}

/** (background, text) of a pill or card: picked or not. */
@Composable
fun chipColors(selected: Boolean): Pair<Color, Color> {
    val theme = Theme.current
    val palette = theme.palette
    return when {
        selected -> palette.primary to palette.onPrimary
        theme.isModern -> palette.surface to palette.textPrimary
        else -> palette.surface.copy(alpha = Dimens.CHIP_OPACITY) to palette.textPrimary
    }
}

/** A pill (or a card with `radius`) that shows whether it's picked; `content` gets the text color. */
@Composable
fun Chip(
    selected: Boolean,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    height: Dp = 44.dp,
    radius: Dp? = null,
    sfx: String? = "click",
    content: @Composable BoxScope.(Color) -> Unit,
) {
    val theme = Theme.current
    val (fill, ink) = chipColors(selected)
    val shape = if (radius == null) Pill else RoundedCornerShape(radius)
    PressableBox(
        onClick = onClick,
        modifier = modifier.height(height),
        shape = shape,
        fill = fill,
        border = if (theme.isModern) null else BorderStroke(2.dp, theme.palette.border),
        shadowDepth = if (theme.isModern) 3.dp else 0.dp,
        ripple = false,
        sfx = sfx,
    ) { content(ink) }
}

/** A segmented selector (lives, counts, Progress tabs): a track of Segment()s. */
@Composable
fun Segmented(height: Dp, modifier: Modifier = Modifier, content: @Composable RowScope.() -> Unit) {
    val theme = Theme.current
    val palette = theme.palette
    if (theme.isModern) {
        Row(
            modifier.height(height).clip(Pill).background(palette.track, Pill).padding(4.dp),
            horizontalArrangement = Arrangement.spacedBy(4.dp),
            content = content,
        )
    } else {
        Row(modifier.height(height).clip(Pill).border(2.dp, palette.border, Pill), content = content)
    }
}

/** One item of Segmented(); Classic keeps `classicFill` when it isn't picked. */
@Composable
fun RowScope.Segment(
    selected: Boolean,
    onClick: () -> Unit,
    weight: Float = 1f,
    classicFill: Color? = null,
    sfx: String? = "click",
    content: @Composable BoxScope.(Color) -> Unit,
) {
    val theme = Theme.current
    val (fill, ink) = chipColors(selected)
    val background = when {
        selected -> fill
        theme.isModern -> Color.Transparent
        else -> classicFill ?: Color.Transparent
    }
    PressableBox(
        onClick = onClick,
        modifier = Modifier.weight(weight).fillMaxHeight(),
        shape = if (theme.isModern) Pill else RectangleShape,
        fill = background,
        sink = false,
        ripple = false,
        sfx = sfx,
    ) { content(ink) }
}
