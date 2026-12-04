package com.flaguessr.ui.game

import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Check
import androidx.compose.material.icons.filled.Close
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextDecoration
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.flaguessr.core.ANSWER_FIELDS
import com.flaguessr.core.AnswerField
import com.flaguessr.core.Mistake
import com.flaguessr.ui.components.InkText
import com.flaguessr.ui.components.Screen
import com.flaguessr.ui.t
import com.flaguessr.ui.theme.Dimens
import com.flaguessr.ui.theme.FontRole
import com.flaguessr.ui.theme.Theme
import com.flaguessr.ui.theme.assetImage
import com.flaguessr.ui.theme.flagPath

/** The mistakes of the game that just ended. */
@Composable
fun ReviewScreen(vm: GameViewModel, onBack: () -> Unit, onGone: () -> Unit) {
    val game = vm.game
    if (game == null) {
        LaunchedEffect(Unit) { onGone() }
        return
    }
    Screen(t("review.title"), onBack) {
        LazyColumn(
            Modifier.weight(1f).width(Dimens.CONTENT_WIDTH),
            contentPadding = PaddingValues(vertical = 12.dp),
            verticalArrangement = Arrangement.spacedBy(10.dp),
        ) {
            items(game.mistakes) { MistakeRow(it) }
        }
    }
}

@Composable
private fun MistakeRow(mistake: Mistake) {
    val palette = Theme.palette
    val field = ANSWER_FIELDS.getValue(mistake.mode)
    val shape = RoundedCornerShape(Dimens.CORNER_RADIUS)
    Row(
        Modifier.fillMaxWidth().clip(shape).background(palette.surface.copy(alpha = 0.55f), shape)
            .border(1.dp, palette.border, shape).padding(10.dp),
        horizontalArrangement = Arrangement.spacedBy(12.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Image(assetImage(flagPath(mistake.asked)), null, Modifier.size(72.dp, 48.dp), contentScale = ContentScale.Fit)
        Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(2.dp)) {
            if (field == AnswerField.CAPITAL) InkText(mistake.asked.name, 15.sp)
            AnswerLine(field.of(mistake.asked).orEmpty(), Icons.Filled.Check, palette.correct)
            AnswerLine(field.of(mistake.picked).orEmpty(), Icons.Filled.Close, palette.wrong, crossed = true)
        }
    }
}

@Composable
private fun AnswerLine(text: String, icon: ImageVector, color: Color, crossed: Boolean = false) {
    Row(horizontalArrangement = Arrangement.spacedBy(4.dp), verticalAlignment = Alignment.CenterVertically) {
        Icon(icon, null, Modifier.size(18.dp), tint = color)
        Text(
            text, Modifier.weight(1f), color = color, fontSize = 18.sp, fontWeight = FontWeight.Bold,
            fontFamily = Theme.current.fonts.family(FontRole.TITLE),
            textDecoration = if (crossed) TextDecoration.LineThrough else null,
            maxLines = 2, overflow = TextOverflow.Ellipsis,
        )
    }
}
