package com.flaguessr.ui.components

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.TextUnit
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.flaguessr.ui.theme.Dimens
import com.flaguessr.ui.theme.FontRole
import com.flaguessr.ui.theme.Theme

@Composable
fun RaisedButton(
    label: String,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    fill: Color? = null,
    color: Color? = null,
    height: Dp = 56.dp,
    size: TextUnit = 24.sp,
    bold: Boolean = false,
    radius: Dp = Dimens.CORNER_RADIUS,
    shadow: Boolean = true,
    shadowColor: Color? = null,
    icon: ImageVector? = null,
    alwaysSink: Boolean = false,
    sfx: String? = "click",
) {
    val theme = Theme.current
    val palette = theme.palette
    val modern = theme.isModern
    val ink = color ?: palette.onPrimary
    PressableBox(
        onClick = onClick,
        modifier = modifier.height(height),
        shape = RoundedCornerShape(if (modern) 16.dp else radius),
        fill = fill ?: palette.primary,
        border = if (modern) null else BorderStroke(2.dp, palette.border),
        shadowDepth = if (shadow || modern) 4.dp else 0.dp,
        shadowColor = shadowColor ?: if (modern) palette.primaryShadow else palette.shadow,
        alwaysSink = alwaysSink,
        sfx = sfx,
    ) {
        Row(horizontalArrangement = Arrangement.spacedBy(10.dp), verticalAlignment = Alignment.CenterVertically) {
            if (icon != null) Icon(icon, null, Modifier.size(size.value.dp), tint = ink)
            InkText(label, size, color = ink, bold = bold || modern)
        }
    }
}

@Composable
fun OutlineButton(
    label: String,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    icon: ImageVector? = null,
    height: Dp = 52.dp,
    size: TextUnit = 22.sp,
    sfx: String? = "click",
) {
    val theme = Theme.current
    val palette = theme.palette
    val modern = theme.isModern
    PressableBox(
        onClick = onClick,
        modifier = modifier.height(height),
        shape = RoundedCornerShape(if (modern) 16.dp else Dimens.CORNER_RADIUS),
        fill = if (modern) palette.surface else null,
        border = if (modern) null else BorderStroke(2.dp, palette.border),
        shadowDepth = if (modern) 4.dp else 0.dp,
        sfx = sfx,
    ) {
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalAlignment = Alignment.CenterVertically) {
            if (icon != null) Icon(icon, null, Modifier.size(size.value.dp), tint = palette.textPrimary)
            InkText(label, size, bold = modern)
        }
    }
}

/** The Settings buttons (Flet's ft.Button with button_style): filled, raised in Classic. */
@Composable
fun StyledButton(
    label: String,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    fill: Color? = null,
    width: Dp? = Dimens.BUTTON_WIDTH,
    size: TextUnit = Dimens.BUTTON_TEXT_SIZE,
    enabled: Boolean = true,
    sfx: String? = "click",
) {
    val theme = Theme.current
    val palette = theme.palette
    val color = fill ?: palette.primary
    PressableBox(
        onClick = onClick,
        modifier = (if (width != null) modifier.width(width) else modifier)
            .height(Dimens.BUTTON_HEIGHT)
            .alpha(if (enabled) 1f else 0.35f),
        shape = RoundedCornerShape(Dimens.CORNER_RADIUS),
        fill = color,
        border = if (theme.isModern) null else BorderStroke(2.dp, palette.border),
        shadowDepth = if (theme.isModern) 0.dp else 3.dp,
        sink = false,
        enabled = enabled,
        sfx = sfx,
    ) {
        InkText(label, size, Modifier.padding(horizontal = 16.dp), color = palette.onPrimary, bold = true, role = FontRole.TITLE)
    }
}

@Composable
fun OptionButton(label: String, onClick: () -> Unit, modifier: Modifier = Modifier, fill: Color? = null) =
    StyledButton(label, onClick, modifier, fill = fill, width = null, size = 18.sp)

/** Progress, settings, back, close: a 42dp square card in Modern, a plain icon in Classic. */
@Composable
fun TopIconButton(
    icon: ImageVector,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    description: String? = null,
    sfx: String? = "click",
) {
    val theme = Theme.current
    val palette = theme.palette
    val playSfx = LocalSfx.current
    if (!theme.isModern) {
        IconButton(onClick = { sfx?.let(playSfx); onClick() }, modifier = modifier) {
            Icon(icon, description, Modifier.size(26.dp), tint = palette.textPrimary)
        }
        return
    }
    PressableBox(
        onClick = onClick,
        modifier = modifier.size(42.dp),
        shape = RoundedCornerShape(14.dp),
        fill = palette.surface,
        shadowDepth = 3.dp,
        sfx = sfx,
    ) {
        Icon(icon, description, Modifier.size(22.dp), tint = palette.icon)
    }
}
