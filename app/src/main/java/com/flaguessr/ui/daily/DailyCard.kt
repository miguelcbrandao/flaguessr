package com.flaguessr.ui.daily

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Cancel
import androidx.compose.material.icons.filled.CheckCircle
import androidx.compose.material.icons.filled.LocalFireDepartment
import androidx.compose.material.icons.filled.Schedule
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
import androidx.compose.ui.unit.dp
import com.flaguessr.core.Daily
import androidx.compose.ui.unit.sp
import com.flaguessr.core.answerOf
import com.flaguessr.core.dayIndex
import com.flaguessr.core.isFinished
import com.flaguessr.core.points
import com.flaguessr.core.shownStreak
import com.flaguessr.core.solvedOn
import com.flaguessr.core.timeToNext
import com.flaguessr.core.todaysGuesses
import com.flaguessr.data.AppData
import com.flaguessr.ui.components.InkText
import com.flaguessr.ui.components.NumberText
import com.flaguessr.ui.components.Panel
import com.flaguessr.ui.components.Pill
import com.flaguessr.ui.components.PressableBox
import com.flaguessr.ui.components.RaisedButton
import com.flaguessr.ui.t
import com.flaguessr.ui.theme.Theme
import kotlinx.coroutines.delay
import java.time.LocalDate
import java.time.LocalDateTime
import java.time.format.DateTimeFormatter

private val DATE_FORMAT = DateTimeFormatter.ofPattern("dd/MM/yyyy")

fun dateText(date: LocalDate): String = date.format(DATE_FORMAT)

/** The clock, read again every second while shown. */
@Composable
fun rememberNow(): LocalDateTime {
    var now by remember { mutableStateOf(LocalDateTime.now()) }
    LaunchedEffect(Unit) {
        while (true) {
            delay(1000)
            now = LocalDateTime.now()
        }
    }
    return now
}

fun countdownText(now: LocalDateTime): String {
    val seconds = timeToNext(now).seconds
    return "%02d:%02d:%02d".format(seconds / 3600, seconds % 3600 / 60, seconds % 60)
}

/** The home's daily challenge card: today's number and streak, then Play or today's result. */
@Composable
fun DailyCard(data: AppData, onPlay: () -> Unit) {
    val palette = Theme.palette
    val modern = Theme.isModern
    val state by data.daily.state.collectAsState()
    val now = rememberNow()
    val today = now.toLocalDate()
    val day = dayIndex(today)
    val answer = answerOf(day, data.schedule)
    val guesses = todaysGuesses(state.day, state.guesses, day)
    val light = palette.onPrimary
    val muted = light.copy(alpha = 0.75f)
    Panel(Modifier.fillMaxWidth(), fill = palette.elevated, gradient = true) {
        Column(verticalArrangement = Arrangement.spacedBy(14.dp)) {
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                Column(verticalArrangement = Arrangement.spacedBy(2.dp)) {
                    InkText(t("daily.title"), 26.sp, color = light, bold = modern)
                    NumberText(t("daily.number", "n" to day + 1, "date" to dateText(today)), 13.sp, color = muted, bold = false)
                }
                Row(horizontalArrangement = Arrangement.spacedBy(2.dp), verticalAlignment = Alignment.CenterVertically) {
                    Icon(Icons.Filled.LocalFireDepartment, t("daily.streak"), Modifier.size(28.dp), tint = palette.gold)
                    NumberText(shownStreak(state.stats, day).toString(), 24.sp, color = light)
                }
            }
            if (!isFinished(guesses, answer)) {
                InkText(t("daily.intro", "max" to Daily.MAX_TRIES), 15.sp, color = muted)
                RaisedButton(
                    t("daily.play"), onPlay, Modifier.fillMaxWidth(), fill = palette.gold, color = palette.onGold,
                    height = 50.dp, size = 22.sp, bold = true, radius = 14.dp, shadow = false,
                    shadowColor = palette.goldShadow, alwaysSink = true, sfx = "bong",
                )
            } else {
                val tries = solvedOn(guesses, answer)
                Row(horizontalArrangement = Arrangement.spacedBy(10.dp), verticalAlignment = Alignment.CenterVertically) {
                    Icon(
                        if (tries != null) Icons.Filled.CheckCircle else Icons.Filled.Cancel, null, Modifier.size(28.dp),
                        tint = if (tries != null) palette.correctLight else palette.wrongLight,
                    )
                    InkText(
                        if (tries != null) t("daily.solved", "n" to tries) else t("daily.missed"), 20.sp,
                        Modifier.weight(1f), color = light,
                    )
                    Box(Modifier.clip(Pill).background(palette.gold, Pill).padding(horizontal = 10.dp, vertical = 3.dp)) {
                        NumberText(t("daily.points", "n" to points(tries)), 14.sp, color = palette.onGold)
                    }
                }
                Row(horizontalArrangement = Arrangement.spacedBy(6.dp), verticalAlignment = Alignment.CenterVertically) {
                    Icon(Icons.Filled.Schedule, null, Modifier.size(16.dp), tint = muted)
                    NumberText(t("daily.next", "t" to countdownText(now)), 13.sp, color = muted, bold = false)
                }
                PressableBox(
                    onClick = onPlay, modifier = Modifier.fillMaxWidth().height(46.dp), shape = RoundedCornerShape(14.dp),
                    border = BorderStroke(2.dp, palette.gold), alwaysSink = true, ripple = false,
                ) {
                    InkText(t("daily.see_result"), 20.sp, color = palette.gold, bold = modern)
                }
            }
        }
    }
}
