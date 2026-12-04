package com.flaguessr.ui.daily

import android.content.ActivityNotFoundException
import android.content.ClipData
import android.content.ClipboardManager
import android.content.Context
import android.content.Intent
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Schedule
import androidx.compose.material.icons.filled.Share
import androidx.compose.material3.Icon
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.flaguessr.core.Daily
import com.flaguessr.core.points
import com.flaguessr.core.shareText
import com.flaguessr.core.shownStreak
import com.flaguessr.core.solvedOn
import com.flaguessr.data.DailyStore
import com.flaguessr.ui.LocalLanguage
import com.flaguessr.ui.components.InkText
import com.flaguessr.ui.components.NumberText
import com.flaguessr.ui.components.Panel
import com.flaguessr.ui.components.RaisedButton
import com.flaguessr.ui.components.Screen
import com.flaguessr.ui.t
import com.flaguessr.ui.theme.Theme
import kotlin.math.round

private const val BAR_MAX = 60
private const val BAR_MIN = 4

/** The daily challenge: the game until today's is finished, then the end screen. */
@Composable
fun DailyScreen(vm: DailyViewModel, store: DailyStore, onHome: () -> Unit) {
    val now = rememberNow()
    LaunchedEffect(Unit) { if (vm.date == null) vm.open() }
    LaunchedEffect(now.toLocalDate()) { vm.checkNewDay() }
    if (vm.date == null) return
    Screen {
        Column(Modifier.weight(1f).fillMaxWidth().padding(horizontal = SIDE)) {
            if (vm.showEnd) EndArea(vm, store, countdownText(now), onHome)
            else GuessBoard(vm.countries, vm.answer, vm.guesses, vm.finished, ::points, vm::guess, onHome)
        }
    }
}

// ---------- End ----------

@Composable
private fun ColumnScope.EndArea(vm: DailyViewModel, store: DailyStore, countdown: String, onHome: () -> Unit) {
    val palette = Theme.palette
    val modern = Theme.isModern
    val language = LocalLanguage.current
    val context = LocalContext.current
    val state by store.state.collectAsState()
    val stats = state.stats
    val tries = solvedOn(vm.guesses, vm.answer)
    val answer = vm.countries.getValue(vm.answer)
    var copied by remember { mutableStateOf(false) }
    Column(Modifier.weight(1f).verticalScroll(rememberScrollState()), verticalArrangement = Arrangement.spacedBy(16.dp)) {
        Row(
            Modifier.fillMaxWidth().padding(top = 10.dp, bottom = 2.dp),
            horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.CenterVertically,
        ) {
            CloseButton(onHome)
            NumberText(t("daily.challenge", "n" to vm.day + 1, "date" to dateText(vm.date!!)), 13.sp,
                color = palette.textMuted, bold = false)
            Spacer(Modifier.size(CLOSE_SIZE))
        }
        ResultPanel(answer, tries, points(tries), t("daily.answer"), t("daily.answer_was"))
        Panel(Modifier.fillMaxWidth(), padding = PaddingValues(horizontal = 16.dp, vertical = 14.dp), radius = 20.dp, shadowDepth = 5.dp) {
            Column {
                Row {
                    val numbers = listOf(shownStreak(stats, vm.day), stats.bestStreak, stats.played)
                    val keys = listOf("daily.streak", "daily.best_streak", "daily.played")
                    for ((value, key) in numbers.zip(keys)) {
                        Column(Modifier.weight(1f), horizontalAlignment = Alignment.CenterHorizontally) {
                            NumberText(value.toString(), 24.sp)
                            InkText(t(key), 12.sp, color = palette.textMuted, textAlign = TextAlign.Center)
                        }
                    }
                }
                InkText(t("daily.by_try"), 13.sp, Modifier.padding(top = 14.dp, bottom = 6.dp), color = palette.textMuted)
                Bars(stats.solves, if (tries != null) tries - 1 else Daily.FAILED)
                Row(Modifier.padding(top = 4.dp), horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                    for (label in (1..Daily.MAX_TRIES).map { it.toString() } + "✕") {
                        Box(Modifier.weight(1f), contentAlignment = Alignment.Center) {
                            NumberText(label, 10.sp, color = palette.textMuted)
                        }
                    }
                }
            }
        }
    }
    Column(Modifier.padding(top = 12.dp, bottom = 24.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
        RaisedButton(
            t("daily.share"),
            { if (!share(context, shareText(vm.day, vm.guesses, vm.answer, vm.countries))) copied = true },
            Modifier.fillMaxWidth(), height = 56.dp, size = 22.sp, icon = Icons.Filled.Share,
        )
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(6.dp, Alignment.CenterHorizontally),
            verticalAlignment = Alignment.CenterVertically) {
            Icon(Icons.Filled.Schedule, null, Modifier.size(16.dp), tint = palette.textMuted)
            NumberText(t("daily.next", "t" to countdown), 13.sp, color = palette.textMuted, bold = false)
            if (copied) InkText(t("daily.copied"), 14.sp, color = palette.textMuted)
        }
    }
}

@Composable
private fun Bars(solves: List<Int>, todaySlot: Int) {
    val palette = Theme.palette
    val top = solves.max().takeIf { it > 0 } ?: 1
    Row(Modifier.fillMaxWidth().height((BAR_MAX + 16).dp), horizontalArrangement = Arrangement.spacedBy(4.dp),
        verticalAlignment = Alignment.Bottom) {
        solves.forEachIndexed { slot, count ->
            Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(2.dp, Alignment.Bottom)) {
                Box(Modifier.fillMaxWidth(), contentAlignment = Alignment.Center) {
                    NumberText(count.toString(), 9.sp, color = palette.textMuted)
                }
                val color = when {
                    slot != todaySlot -> palette.primary.copy(alpha = 0.35f)
                    slot == Daily.FAILED -> palette.wrong
                    else -> palette.correct
                }
                val height = maxOf(BAR_MIN, round(BAR_MAX.toDouble() * count / top).toInt())
                Box(
                    Modifier.fillMaxWidth().height(height.dp)
                        .clip(RoundedCornerShape(topStart = 4.dp, topEnd = 4.dp, bottomStart = 2.dp, bottomEnd = 2.dp))
                        .background(color),
                )
            }
        }
    }
}

/** The phone's share sheet; false if there is none, after copying the text instead. */
private fun share(context: Context, text: String): Boolean {
    val send = Intent(Intent.ACTION_SEND).apply {
        type = "text/plain"
        putExtra(Intent.EXTRA_TEXT, text)
    }
    return try {
        context.startActivity(Intent.createChooser(send, null))
        true
    } catch (_: ActivityNotFoundException) {
        context.getSystemService(ClipboardManager::class.java).setPrimaryClip(ClipData.newPlainText("Flaguessr", text))
        false
    }
}
