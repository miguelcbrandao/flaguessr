package com.flaguessr.ui.components

import androidx.compose.animation.core.animateDpAsState
import androidx.compose.animation.core.tween
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.interaction.collectIsPressedAsState
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxScope
import androidx.compose.foundation.layout.offset
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.material3.ripple
import androidx.compose.runtime.Composable
import androidx.compose.runtime.compositionLocalOf
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Shape
import androidx.compose.ui.graphics.drawOutline
import androidx.compose.ui.graphics.drawscope.translate
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.TextUnit
import androidx.compose.ui.unit.dp
import com.flaguessr.ui.theme.Dimens
import com.flaguessr.ui.theme.FontRole
import com.flaguessr.ui.theme.Theme

/** Plays a sound effect by name ("click", "error"...). Silent until the sounds are added. */
val LocalSfx = compositionLocalOf<(String) -> Unit> { {} }

val Pill = RoundedCornerShape(percent = 50)

/** `role` follows the size by default: small texts use the "small" font. */
@Composable
fun InkText(
    text: String,
    size: TextUnit,
    modifier: Modifier = Modifier,
    color: Color? = null,
    bold: Boolean = false,
    role: FontRole? = null,
    maxLines: Int = Int.MAX_VALUE,
    overflow: TextOverflow = TextOverflow.Clip,
    textAlign: TextAlign? = null,
) {
    val theme = Theme.current
    val fontRole = role ?: if (size.value <= Dimens.SMALL_TEXT_SIZE) FontRole.SMALL else FontRole.TITLE
    Text(
        text = text,
        modifier = modifier,
        color = color ?: theme.palette.textPrimary,
        fontSize = size,
        fontFamily = theme.fonts.family(fontRole),
        fontWeight = if (bold) FontWeight.Bold else FontWeight.Normal,
        maxLines = maxLines,
        overflow = overflow,
        textAlign = textAlign,
    )
}

@Composable
fun NumberText(
    text: String, size: TextUnit, modifier: Modifier = Modifier, color: Color? = null, bold: Boolean = true,
) = InkText(text, size, modifier, color, bold, FontRole.NUMBER)

@Composable
fun SectionTitle(text: String, modifier: Modifier = Modifier) = InkText(text, Dimens.SECTION_SIZE, modifier)

/** A solid shadow (no blur) `depth` below the shape: the flat look of both styles. */
fun Modifier.solidShadow(depth: Dp, color: Color, shape: Shape): Modifier =
    if (depth <= 0.dp) this else drawBehind {
        val outline = shape.createOutline(size, layoutDirection, this)
        translate(top = depth.toPx()) { drawOutline(outline, color) }
    }

@Composable
fun highlightGradient(): Brush {
    val palette = Theme.palette
    return Brush.linearGradient(listOf(palette.highlightStart, palette.highlightEnd))
}

/** A tappable box. In Modern (or with `alwaysSink`) it sinks ~3dp and its shadow shrinks
 *  while pressed, unless `sink` is false; otherwise `ripple` shows the ink ripple. */
@Composable
fun PressableBox(
    onClick: (() -> Unit)?,
    modifier: Modifier = Modifier,
    shape: Shape = RoundedCornerShape(Dimens.CORNER_RADIUS),
    fill: Color? = null,
    brush: Brush? = null,
    border: BorderStroke? = null,
    shadowDepth: Dp = 0.dp,
    shadowColor: Color? = null,
    alwaysSink: Boolean = false,
    sink: Boolean = true,
    ripple: Boolean = true,
    sfx: String? = "click",
    enabled: Boolean = true,
    contentAlignment: Alignment = Alignment.Center,
    content: @Composable BoxScope.() -> Unit,
) {
    val theme = Theme.current
    val playSfx = LocalSfx.current
    val interaction = remember { MutableInteractionSource() }
    val pressed by interaction.collectIsPressedAsState()
    val sinks = (alwaysSink || theme.isModern) && sink
    val down = sinks && pressed && onClick != null && enabled
    val sinkOffset by animateDpAsState(if (down) 3.dp else 0.dp, tween(Dimens.PRESS_MS / 2), label = "press")
    val depth = if (down && shadowDepth > 0.dp) 1.dp else shadowDepth
    var box = modifier
        .offset(y = sinkOffset)
        .solidShadow(depth, shadowColor ?: theme.palette.shadow, shape)
        .clip(shape)
    if (brush != null) box = box.background(brush, shape)
    else if (fill != null) box = box.background(fill, shape)
    if (border != null) box = box.border(border, shape)
    if (onClick != null) {
        box = box.clickable(
            interactionSource = interaction,
            indication = if (!sinks && ripple) ripple() else null,
            enabled = enabled,
        ) {
            sfx?.let(playSfx)
            onClick()
        }
    }
    Box(box, contentAlignment = contentAlignment, content = content)
}
