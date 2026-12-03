package com.flaguessr.ui.components

import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.tween
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Icon
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.flaguessr.core.TextFit
import com.flaguessr.core.fitSize
import com.flaguessr.ui.theme.Dimens
import com.flaguessr.ui.theme.FontRole
import com.flaguessr.ui.theme.Theme
import com.flaguessr.ui.theme.assetImage

private const val KEYS = "ABCD"

/** One answer: a name (`text`) or a flag (`flag`, its asset path), as a list row or a grid card.
 *  After an answer: `fill` green or red, `mark` (✓ or ✕) in place of the letter, and
 *  `revealFlag`/`revealText` show the option's flag or name. `hintRoom` keeps room for that flag. */
@Composable
fun ChoiceButton(
    index: Int,
    grid: Boolean,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    text: String? = null,
    flag: String? = null,
    hintRoom: Boolean = false,
    revealFlag: String? = null,
    revealText: String? = null,
    fill: Color? = null,
    mark: ImageVector? = null,
    faded: Boolean = false,
    enabled: Boolean = true,
) {
    val theme = Theme.current
    val palette = theme.palette
    val modern = theme.isModern
    val answered = fill != null
    val background = fill ?: if (modern) palette.surface else palette.primary
    val ink = if (modern && !answered) palette.textPrimary else palette.onPrimary
    val alpha by animateFloatAsState(if (faded) palette.faded else 1f, tween(150), label = "fade")

    val height = when {
        grid -> Dimens.GRID_CHOICE_HEIGHT
        flag == null -> Dimens.LIST_CHOICE_HEIGHT
        else -> Dimens.LIST_FLAG_CHOICE_HEIGHT
    }
    val width = if (grid) Dimens.HALF_BUTTON_WIDTH else Dimens.CONTENT_WIDTH
    val labelSize = if (grid) {
        fitSize(text.orEmpty(), TextFit.GRID_LABEL_WIDTH, TextFit.CHOICE_MAX_LINES, TextFit.GRID_CHOICE_SIZE, TextFit.GRID_CHOICE_MIN_SIZE)
    } else {
        val room = TextFit.LIST_LABEL_WIDTH - if (hintRoom) (Dimens.HINT_FLAG_WIDTH + Dimens.HINT_GAP).value.toInt() else 0
        fitSize(text.orEmpty(), room, TextFit.LIST_CHOICE_LINES, TextFit.CHOICE_TEXT_SIZE, TextFit.CHOICE_MIN_SIZE)
    }

    @Composable
    fun Main(mod: Modifier) {
        Box(mod, contentAlignment = if (grid) Alignment.Center else Alignment.CenterStart) {
            if (flag != null) {
                Image(assetImage(flag), null, Modifier.fillMaxSize(), contentScale = ContentScale.Fit)
            } else {
                InkText(
                    text.orEmpty(), labelSize.sp, color = ink, bold = modern, role = FontRole.TITLE,
                    maxLines = if (grid) TextFit.CHOICE_MAX_LINES else TextFit.LIST_CHOICE_LINES,
                    overflow = TextOverflow.Ellipsis,
                    textAlign = if (grid) TextAlign.Center else TextAlign.Start,
                )
            }
        }
    }

    @Composable
    fun HintFlag() {
        if (revealFlag != null) {
            Image(assetImage(revealFlag), null, Modifier.size(Dimens.HINT_FLAG_WIDTH, Dimens.HINT_FLAG_HEIGHT),
                contentScale = ContentScale.Fit)
        }
    }

    @Composable
    fun HintText() {
        if (revealText != null) {
            InkText(revealText, Dimens.HINT_TEXT_SIZE, color = ink, maxLines = 1, overflow = TextOverflow.Ellipsis,
                textAlign = if (grid) TextAlign.Center else TextAlign.Start)
        }
    }

    PressableBox(
        onClick = onClick,
        modifier = modifier.size(width, height).alpha(alpha),
        shape = RoundedCornerShape(if (modern) 18.dp else Dimens.CORNER_RADIUS),
        fill = background,
        border = if (modern) null else BorderStroke(2.dp, palette.border),
        shadowDepth = if (modern) 4.dp else 3.dp,
        sink = false,
        enabled = enabled,
        contentAlignment = Alignment.TopStart,
        sfx = null,
    ) {
        if (grid) {
            Column(
                Modifier.fillMaxSize().padding(start = 8.dp, end = 8.dp, top = 32.dp, bottom = 8.dp),
                verticalArrangement = Arrangement.spacedBy(2.dp),
                horizontalAlignment = Alignment.CenterHorizontally,
            ) {
                Main(Modifier.weight(1f).fillMaxWidth())
                HintFlag()
                HintText()
            }
        } else {
            Column(Modifier.fillMaxSize().padding(start = 52.dp, end = 12.dp, top = 6.dp, bottom = 6.dp)) {
                Row(
                    Modifier.weight(1f).fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(Dimens.HINT_GAP),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Main(Modifier.weight(1f).fillMaxSize())
                    HintFlag()
                }
                HintText()
            }
        }
        val badgeTop = if (grid) 6.dp else (height - 4.dp - 26.dp) / 2
        val badgeStart = if (grid) 6.dp else 14.dp
        val badgeShape = CircleShape
        var badge = Modifier.padding(start = badgeStart, top = badgeTop).size(26.dp)
        badge = if (modern) {
            badge.background(if (answered) palette.onPrimary.copy(alpha = 0.25f) else palette.badge, badgeShape)
        } else {
            badge.border(1.5.dp, palette.onPrimary.copy(alpha = 0.6f), badgeShape)
        }
        val badgeInk = if (modern && !answered) palette.onBadge else palette.onPrimary
        Box(badge, contentAlignment = Alignment.Center) {
            if (mark != null) {
                Icon(mark, null, Modifier.size(Dimens.CHOICE_MARK_SIZE), tint = badgeInk)
            } else {
                NumberText(KEYS[index].toString(), 13.sp, color = badgeInk)
            }
        }
    }
}
