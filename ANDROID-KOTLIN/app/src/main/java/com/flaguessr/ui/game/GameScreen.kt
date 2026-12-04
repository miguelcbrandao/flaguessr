package com.flaguessr.ui.game

import androidx.activity.compose.BackHandler
import androidx.compose.animation.core.Animatable
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect
import androidx.compose.animation.core.EaseIn
import androidx.compose.animation.core.EaseOut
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
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.AllInclusive
import androidx.compose.material.icons.filled.Check
import androidx.compose.material.icons.filled.Close
import androidx.compose.material.icons.filled.Favorite
import androidx.compose.material.icons.filled.Timer
import androidx.compose.material.icons.rounded.Star
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.flaguessr.core.ANSWER_FIELDS
import com.flaguessr.core.Rush
import com.flaguessr.core.TextFit
import com.flaguessr.core.fitSize
import com.flaguessr.core.heartSize
import com.flaguessr.core.startingLives
import com.flaguessr.data.AppData
import com.flaguessr.ui.components.ChoiceButton
import com.flaguessr.ui.components.InkText
import com.flaguessr.ui.components.LocalSfx
import com.flaguessr.ui.components.NumberText
import com.flaguessr.ui.components.Pill
import com.flaguessr.ui.components.PressableBox
import com.flaguessr.ui.components.Screen
import com.flaguessr.ui.components.TopIconButton
import com.flaguessr.ui.components.highlightGradient
import com.flaguessr.ui.components.solidShadow
import com.flaguessr.ui.t
import com.flaguessr.ui.theme.AssetImages
import com.flaguessr.ui.theme.Dimens
import com.flaguessr.ui.theme.Theme
import com.flaguessr.ui.theme.assetImage
import com.flaguessr.ui.theme.flagPath
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import kotlin.math.ceil

private const val FLAG_START_OFFSET = 0.4f

@Composable
fun GameScreen(vm: GameViewModel, data: AppData, onHome: () -> Unit, onBack: () -> Unit, onReview: () -> Unit) {
    val sfx = LocalSfx.current
    LifecycleEventEffect(Lifecycle.Event.ON_PAUSE) { vm.appHidden() }
    if (vm.game == null) {  // the app was closed and reopened here: the game is gone
        LaunchedEffect(Unit) { onHome() }
        return
    }
    BackHandler {
        sfx("click")
        onBack()
    }
    val restart = { if (!vm.restart()) onHome() }
    Screen {
        Column(Modifier.weight(1f).width(Dimens.CONTENT_WIDTH).padding(top = 8.dp)) {
            when (vm.stage) {
                Stage.PLAYING -> PlayArea(vm, data, onHome)
                Stage.END -> EndArea(vm, data, onBack, onHome, restart, onReview)
                Stage.RUSH_END -> RushEndArea(vm, onBack, onHome, restart, onReview)
            }
        }
    }
    if (vm.leaveAsked) {
        AlertDialog(
            onDismissRequest = {},
            title = { Text(t("game.leave_title")) },
            dismissButton = { TextButton({ vm.stay() }) { Text(t("game.stay")) } },
            confirmButton = { TextButton({ vm.confirmLeave(); onHome() }) { Text(t("game.leave")) } },
        )
    }
}

@Composable
private fun PlayArea(vm: GameViewModel, data: AppData, onHome: () -> Unit) {
    val question = vm.question ?: return
    val preferences by data.preferences.values.collectAsState()
    val records by data.records.records.collectAsState()
    val assets = LocalContext.current.assets
    val slide = remember { Animatable(FLAG_START_OFFSET) }
    val fade = remember { Animatable(0f) }
    val choicesFade = remember { Animatable(0f) }
    LaunchedEffect(question.id, vm.leaving) {
        if (vm.leaving) {
            launch { slide.animateTo(-FLAG_START_OFFSET, tween(Dimens.FLAG_OUT_MS, easing = EaseIn)) }
            launch { choicesFade.animateTo(0f, tween(Dimens.CHOICES_FADE_MS, easing = EaseIn)) }
            fade.animateTo(0f, tween(Dimens.FLAG_OUT_MS, easing = EaseIn))
        } else {
            slide.snapTo(FLAG_START_OFFSET)
            fade.snapTo(0f)
            choicesFade.snapTo(0f)
            launch { slide.animateTo(0f, tween(Dimens.FLAG_SLIDE_MS, easing = EaseOut)) }
            launch { choicesFade.animateTo(1f, tween(Dimens.CHOICES_FADE_MS, easing = EaseIn)) }
            fade.animateTo(1f, tween(Dimens.FLAG_SLIDE_MS, easing = EaseOut))
        }
    }
    LaunchedEffect(question.id) {  // the next flag is ready before it's needed
        val next = question.next ?: return@LaunchedEffect
        if (question.mode != "match") withContext(Dispatchers.IO) { AssetImages.load(assets, flagPath(next)) }
    }

    Column(verticalArrangement = Arrangement.spacedBy(Dimens.GAP)) {
        if (vm.clock == null) {
            val settings = vm.settings!!
            ClassicStatus(vm, startingLives(settings.flagCount), records[settings.recordKey], onHome)
        } else {
            RushStatus(vm)
        }
        FlagFrame(question, Modifier.graphicsLayer {
            translationX = slide.value * size.width
            alpha = fade.value
        })
        if (question.mode == "capitals") {
            Box(Modifier.width(Dimens.CONTENT_WIDTH).height(Dimens.QUESTION_HEIGHT), contentAlignment = Alignment.Center) {
                val size = fitSize(question.country.name, TextFit.CONTENT_WIDTH, 2, Dimens.QUESTION_SIZE.value.toInt(), TextFit.CHOICE_MIN_SIZE)
                InkText(question.country.name, size.sp, maxLines = 2, overflow = TextOverflow.Ellipsis, textAlign = TextAlign.Center)
            }
        }
        Choices(vm, question, preferences.layout == "grid", preferences.colorblind || Theme.isModern || vm.clock != null,
            Modifier.padding(top = 16.dp).alpha(choicesFade.value))
    }
}

@Composable
private fun FlagFrame(question: Question, modifier: Modifier) {
    val palette = Theme.palette
    val modern = Theme.isModern
    val shape = RoundedCornerShape(if (modern) 22.dp else Dimens.CORNER_RADIUS)
    var frame = modifier.size(Dimens.CONTENT_WIDTH, Dimens.FRAME_HEIGHT)
        .solidShadow(if (modern) 6.dp else 5.dp, palette.shadow, shape)
        .clip(shape).background(palette.surface, shape)
    if (!modern) frame = frame.border(3.dp, palette.border, shape)
    Box(frame.padding(Dimens.FRAME_PADDING), contentAlignment = Alignment.Center) {
        val country = question.country
        if (question.mode == "match") {
            val size = fitSize(country.name, Dimens.FLAG_WIDTH.value.toInt(), 3, Dimens.FRAME_NAME_SIZE.value.toInt(), TextFit.CHOICE_TEXT_SIZE)
            InkText(country.name, size.sp, maxLines = 3, overflow = TextOverflow.Ellipsis, textAlign = TextAlign.Center)
        } else {
            Image(assetImage(flagPath(country)), null, Modifier.fillMaxSize(), contentScale = ContentScale.Fit)
        }
    }
}

@Composable
private fun Choices(vm: GameViewModel, question: Question, grid: Boolean, marks: Boolean, modifier: Modifier) {
    val palette = Theme.palette
    val picked = vm.picked
    val match = question.mode == "match"
    val field = ANSWER_FIELDS.getValue(question.mode)

    @Composable
    fun Choice(index: Int) {
        val country = question.choices[index]
        val right = country.code == question.country.code
        val chosen = index == picked
        val answered = picked != null
        ChoiceButton(
            index, grid, { vm.choose(index) },
            text = if (match) null else field.of(country),
            flag = if (match) flagPath(country) else null,
            hintRoom = question.mode == "flags",
            revealFlag = if (answered && question.mode == "flags") flagPath(country) else null,
            revealText = if (answered && question.mode != "flags") country.name else null,
            fill = when {
                !answered -> null
                right -> palette.correct
                chosen -> palette.wrong
                else -> null
            },
            mark = when {
                !answered || !marks -> null
                right -> Icons.Filled.Check
                chosen -> Icons.Filled.Close
                else -> null
            },
            faded = answered && !right && !chosen,
        )
    }

    val count = question.choices.size
    Column(modifier, verticalArrangement = Arrangement.spacedBy(Dimens.GAP)) {
        if (grid) {
            for (row in (0 until count).chunked(2)) {
                Row(horizontalArrangement = Arrangement.spacedBy(Dimens.GAP)) { for (i in row) Choice(i) }
            }
        } else {
            for (i in 0 until count) Choice(i)
        }
    }
}

@Composable
private fun ClassicStatus(vm: GameViewModel, fullLives: Int, best: Int?, onHome: () -> Unit) {
    val palette = Theme.palette
    val modern = Theme.isModern
    Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
        Row(horizontalArrangement = Arrangement.spacedBy(10.dp), verticalAlignment = Alignment.CenterVertically) {
            TopIconButton(Icons.Filled.Close, onHome)
            val fraction = if (vm.total > 0) vm.shown.toFloat() / vm.total else 0f
            Bar(fraction, 12.dp, if (modern) highlightGradient() else Brush.linearGradient(listOf(palette.accent, palette.accent)),
                Modifier.weight(1f))
            Hearts(vm.lives, fullLives)
        }
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.CenterVertically) {
            var text = "${vm.shown}/${vm.total}"
            if (best != null && best > 0) text += " · " + t("game.best", "best" to best)
            NumberText(text, 15.sp, color = palette.textMuted)
            ScorePill(vm.score)
        }
    }
}

/** A rounded track filled to `fraction`. */
@Composable
private fun Bar(fraction: Float, height: Dp, fill: Brush, modifier: Modifier) {
    Box(modifier.height(height).clip(Pill).background(Theme.palette.track, Pill)) {
        if (fraction > 0f) Box(Modifier.fillMaxWidth(fraction.coerceAtMost(1f)).height(height).clip(Pill).background(fill, Pill))
    }
}

@Composable
private fun Hearts(lives: Int?, full: Int) {
    val palette = Theme.palette
    if (lives == null) {
        Icon(Icons.Filled.AllInclusive, null, Modifier.size((TextFit.HEART_SIZE + 6).dp), tint = palette.textPrimary)
        return
    }
    val size = heartSize(full).dp
    Row(horizontalArrangement = Arrangement.spacedBy(TextFit.HEART_SPACING.dp)) {
        for (i in 0 until full) {
            Icon(Icons.Filled.Favorite, null, Modifier.size(size).alpha(if (i < lives) 1f else 0.2f), tint = palette.heart)
        }
    }
}

@Composable
private fun ScorePill(score: Int) {
    val palette = Theme.palette
    if (Theme.isModern) {
        Row(
            Modifier.solidShadow(3.dp, palette.goldShadow, Pill).clip(Pill).background(palette.gold, Pill)
                .padding(horizontal = 14.dp, vertical = 4.dp),
            horizontalArrangement = Arrangement.spacedBy(6.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Icon(Icons.Rounded.Star, null, Modifier.size(20.dp), tint = palette.onGold)
            NumberText(score.toString(), 20.sp, color = palette.onGold)
        }
        return
    }
    Row(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalAlignment = Alignment.CenterVertically) {
        InkText(t("game.score"), 17.sp)
        Box(Modifier.clip(Pill).background(palette.primary, Pill).border(2.dp, palette.border, Pill)
            .padding(horizontal = 12.dp, vertical = 2.dp)) {
            NumberText(score.toString(), 20.sp, color = palette.onPrimary)
        }
    }
}

@Composable
private fun RushStatus(vm: GameViewModel) {
    val palette = Theme.palette
    val clock = vm.clock ?: return
    val red = vm.clockRed
    val ink = if (red) palette.wrong else palette.textPrimary
    Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.CenterVertically) {
            PressableBox(
                onClick = { vm.askLeave() },
                modifier = Modifier.size(38.dp),
                shape = RoundedCornerShape(12.dp),
                fill = palette.surface,
                border = palette.cardBorder?.let { BorderStroke(2.dp, it) },
                shadowDepth = 3.dp,
                sink = false,
                ripple = false,
                sfx = null,
            ) { Icon(Icons.Filled.Close, null, Modifier.size(20.dp), tint = palette.icon) }
            Row(horizontalArrangement = Arrangement.spacedBy(6.dp), verticalAlignment = Alignment.CenterVertically) {
                Row(
                    Modifier.size(116.dp, 40.dp).solidShadow(3.dp, palette.shadow, Pill).clip(Pill)
                        .background(palette.surface, Pill).border(2.dp, if (red) palette.wrong else palette.border, Pill),
                    horizontalArrangement = Arrangement.spacedBy(6.dp, Alignment.CenterHorizontally),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    val seconds = ceil(vm.clockLeft).toInt()
                    Icon(Icons.Filled.Timer, null, Modifier.size(20.dp), tint = ink)
                    NumberText("${seconds / 60}:${"%02d".format(seconds % 60)}", 22.sp, color = ink)
                }
                if (vm.penaltyShown) {
                    Box(Modifier.clip(Pill).background(palette.wrong, Pill).padding(horizontal = 8.dp, vertical = 2.dp)) {
                        NumberText("−${Rush.PENALTY}s", 14.sp, color = palette.onPrimary)
                    }
                }
            }
            Row(horizontalArrangement = Arrangement.spacedBy(4.dp), verticalAlignment = Alignment.CenterVertically) {
                Icon(Icons.Rounded.Star, null, Modifier.size(24.dp), tint = palette.gold)
                NumberText(vm.score.toString(), 22.sp)
            }
        }
        val fill = if (red) palette.wrong else palette.accent
        Bar((vm.clockLeft / clock.duration).toFloat(), 10.dp, Brush.linearGradient(listOf(fill, fill)), Modifier.fillMaxWidth())
    }
}
