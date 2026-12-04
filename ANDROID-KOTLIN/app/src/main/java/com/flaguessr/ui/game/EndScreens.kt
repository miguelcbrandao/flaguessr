package com.flaguessr.ui.game

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.EmojiEvents
import androidx.compose.material.icons.filled.Replay
import androidx.compose.material.icons.filled.SentimentDissatisfied
import androidx.compose.material.icons.filled.SentimentVerySatisfied
import androidx.compose.material.icons.filled.TimerOff
import androidx.compose.material.icons.rounded.Home
import androidx.compose.material3.Icon
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.flaguessr.core.correct
import com.flaguessr.core.isWon
import com.flaguessr.core.mistakes
import com.flaguessr.core.score
import com.flaguessr.core.shownResults
import com.flaguessr.data.AppData
import com.flaguessr.ui.components.InkText
import com.flaguessr.ui.components.NumberText
import com.flaguessr.ui.components.OutlineButton
import com.flaguessr.ui.components.Panel
import com.flaguessr.ui.components.Pill
import com.flaguessr.ui.components.RaisedButton
import com.flaguessr.ui.components.TopIconButton
import com.flaguessr.ui.components.highlightGradient
import com.flaguessr.ui.components.solidShadow
import com.flaguessr.ui.t
import com.flaguessr.ui.theme.Dimens
import com.flaguessr.ui.theme.Theme
import kotlin.math.max

/** The end grid's squares shrink so a long game still fits. */
private fun squareSize(answers: Int, modern: Boolean): Int = when {
    answers <= 30 -> if (modern) 20 else 18
    answers <= 80 -> 12
    else -> 7
}

@Composable
fun ColumnScope.EndArea(
    vm: GameViewModel, data: AppData, onBack: () -> Unit, onHome: () -> Unit, onPlayAgain: () -> Unit, onReview: () -> Unit,
) {
    val game = vm.game ?: return
    val records by data.records.records.collectAsState()
    val palette = Theme.palette
    val modern = Theme.isModern
    val won = isWon(game)
    val best = records[vm.settings!!.recordKey]
    TopRow(onBack, onHome)
    Column(
        Modifier.weight(1f).fillMaxWidth(),
        verticalArrangement = Arrangement.spacedBy(8.dp, Alignment.CenterVertically),
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        if (modern) {
            Box(
                Modifier.size(112.dp).solidShadow(6.dp, palette.primaryShadow, CircleShape).clip(CircleShape)
                    .background(highlightGradient(), CircleShape),
                contentAlignment = Alignment.Center,
            ) { Icon(Icons.Filled.EmojiEvents, null, Modifier.size(58.dp), tint = palette.gold) }
        } else {
            Icon(
                if (won) Icons.Filled.SentimentVerySatisfied else Icons.Filled.SentimentDissatisfied, null,
                Modifier.size(96.dp), tint = if (won) palette.correct else palette.wrong,
            )
        }
        if (won) InkText(t("game.congrats"), 26.sp, bold = modern)
        InkText(t(if (won) "game.won" else "game.over"), 44.sp, bold = modern, textAlign = TextAlign.Center)
        Spacer(Modifier.height(6.dp))
        Panel(Modifier.width(Dimens.CONTENT_WIDTH)) {
            Column(Modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(12.dp), horizontalAlignment = Alignment.CenterHorizontally) {
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalAlignment = Alignment.CenterVertically) {
                    InkText(t("game.score") + ":", 20.sp)
                    NumberText(game.score.toString(), 40.sp)
                }
                val size = squareSize(game.results.size, modern)
                val radius = if (modern && size == 20) 6 else max(2, size / 4)
                ResultGrid(game.results, size.dp, max(2, size / 4).dp, radius.dp, Arrangement.Center)
                if (vm.newRecord || (best != null && best > 0)) RecordLine(vm.newRecord, best)
            }
        }
    }
    Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
        RaisedButton(t("game.play_again"), onPlayAgain, Modifier.fillMaxWidth(), sfx = "bong")
        if (game.mistakes.isNotEmpty()) {
            OutlineButton(t("game.review"), onReview, Modifier.fillMaxWidth(), icon = Icons.Filled.Replay)
        } else {
            InkText(t("game.no_mistakes"), 20.sp, Modifier.fillMaxWidth(), palette.correct, textAlign = TextAlign.Center)
        }
        Spacer(Modifier.height(16.dp))
    }
}

@Composable
private fun RecordLine(newRecord: Boolean, best: Int?) {
    val palette = Theme.palette
    val color = if (newRecord) palette.record else palette.textPrimary
    var line = Modifier.clip(Pill)
    if (Theme.isModern) {
        if (newRecord) line = line.background(palette.recordSoft, Pill)
        line = line.padding(horizontal = 14.dp, vertical = 6.dp)
    }
    Row(line, horizontalArrangement = Arrangement.spacedBy(4.dp), verticalAlignment = Alignment.CenterVertically) {
        Icon(Icons.Filled.EmojiEvents, null, Modifier.size(20.dp), tint = color)
        InkText(if (newRecord) t("game.new_record") else t("game.best", "best" to (best ?: 0)), 20.sp, color = color)
    }
}

@Composable
fun ColumnScope.RushEndArea(vm: GameViewModel, onBack: () -> Unit, onHome: () -> Unit, onPlayAgain: () -> Unit, onReview: () -> Unit) {
    val game = vm.game ?: return
    val clock = vm.clock ?: return
    val palette = Theme.palette
    val errors = mistakes(game)
    TopRow(onBack, onHome)
    Column(
        Modifier.weight(1f).fillMaxWidth(),
        verticalArrangement = Arrangement.spacedBy(8.dp, Alignment.CenterVertically),
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        Icon(Icons.Filled.TimerOff, null, Modifier.size(96.dp), tint = palette.primary)
        InkText(t("game.times_up"), 40.sp, bold = Theme.isModern, textAlign = TextAlign.Center)
        Spacer(Modifier.height(6.dp))
        Panel(Modifier.width(Dimens.CONTENT_WIDTH)) {
            Column(Modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(12.dp), horizontalAlignment = Alignment.CenterHorizontally) {
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalAlignment = Alignment.Bottom) {
                    NumberText(score(game).toString(), 52.sp, Modifier.alignByBaseline())
                    InkText(t("game.score"), 20.sp, Modifier.alignByBaseline())
                }
                InkText(
                    t("game.rush_summary", "c" to correct(game), "e" to errors, "d" to clock.duration), 15.sp,
                    color = palette.textMuted, role = com.flaguessr.ui.theme.FontRole.SMALL, textAlign = TextAlign.Center,
                )
                ResultGrid(shownResults(game), 20.dp, 4.dp, 6.dp, Arrangement.Start, Modifier.width((10 * 20 + 9 * 4).dp))
                if (vm.newRecord) {
                    Row(
                        Modifier.clip(Pill).background(palette.recordSoft, Pill).padding(horizontal = 14.dp, vertical = 6.dp),
                        horizontalArrangement = Arrangement.spacedBy(4.dp),
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        Icon(Icons.Filled.EmojiEvents, null, Modifier.size(20.dp), tint = palette.record)
                        InkText(t("game.new_record"), 18.sp, color = palette.record)
                    }
                }
            }
        }
    }
    Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
        RaisedButton(t("game.play_again"), onPlayAgain, Modifier.fillMaxWidth(), sfx = "bong")
        if (errors > 0) {
            OutlineButton(t("game.review_count", "n" to errors), onReview, Modifier.fillMaxWidth(), icon = Icons.Filled.Replay)
        }
        Spacer(Modifier.height(16.dp))
    }
}

@Composable
private fun TopRow(onBack: () -> Unit, onHome: () -> Unit) {
    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
        TopIconButton(Icons.AutoMirrored.Filled.ArrowBack, onBack)
        TopIconButton(Icons.Rounded.Home, onHome)
    }
}

/** One green or red square per answer. */
@Composable
private fun ResultGrid(
    results: List<Boolean>, size: Dp, spacing: Dp, radius: Dp, arrangement: Arrangement.Horizontal,
    modifier: Modifier = Modifier,
) {
    val palette = Theme.palette
    FlowRow(
        modifier,
        horizontalArrangement = Arrangement.spacedBy(spacing, if (arrangement == Arrangement.Center) Alignment.CenterHorizontally else Alignment.Start),
        verticalArrangement = Arrangement.spacedBy(spacing),
    ) {
        for (right in results) {
            Box(Modifier.size(size).clip(RoundedCornerShape(radius)).background(if (right) palette.correct else palette.wrong))
        }
    }
}
