package com.flaguessr.ui.guess

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.flaguessr.core.guessPoints
import com.flaguessr.core.solvedOn
import com.flaguessr.data.GuessStore
import com.flaguessr.ui.components.InkText
import com.flaguessr.ui.components.NumberText
import com.flaguessr.ui.components.Panel
import com.flaguessr.ui.components.RaisedButton
import com.flaguessr.ui.components.Screen
import com.flaguessr.ui.daily.CLOSE_SIZE
import com.flaguessr.ui.daily.CloseButton
import com.flaguessr.ui.daily.GuessBoard
import com.flaguessr.ui.daily.ResultPanel
import com.flaguessr.ui.daily.SIDE
import com.flaguessr.ui.t
import com.flaguessr.ui.theme.FontRole
import com.flaguessr.ui.theme.Theme

/** Country Guess: the game until the country is found or the tries run out, then the end screen. */
@Composable
fun GuessScreen(vm: GuessViewModel, store: GuessStore, onHome: () -> Unit) {
    LaunchedEffect(Unit) { if (vm.answer.isEmpty()) vm.open() }
    if (vm.answer.isEmpty()) return
    Screen {
        Column(Modifier.weight(1f).fillMaxWidth().padding(horizontal = SIDE)) {
            if (vm.showEnd) EndArea(vm, store, onHome)
            else GuessBoard(vm.countries, vm.answer, vm.guesses, vm.finished, ::guessPoints, vm::guess, onHome)
        }
    }
}

@Composable
private fun ColumnScope.EndArea(vm: GuessViewModel, store: GuessStore, onHome: () -> Unit) {
    val palette = Theme.palette
    val state by store.state.collectAsState()
    val tries = solvedOn(vm.guesses, vm.answer)
    Column(Modifier.weight(1f).verticalScroll(rememberScrollState()), verticalArrangement = Arrangement.spacedBy(16.dp)) {
        Row(
            Modifier.fillMaxWidth().padding(top = 10.dp, bottom = 2.dp),
            horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.CenterVertically,
        ) {
            CloseButton(onHome)
            InkText(t("mode.guess"), 21.sp, role = FontRole.TITLE)
            Spacer(Modifier.size(CLOSE_SIZE))
        }
        ResultPanel(vm.countries.getValue(vm.answer), tries, guessPoints(tries), t("guess.answer"), t("guess.answer_was"))
        Panel(Modifier.fillMaxWidth(), padding = PaddingValues(horizontal = 16.dp, vertical = 14.dp), radius = 20.dp, shadowDepth = 5.dp) {
            Row {
                val numbers = listOf(state.streak.streak, state.streak.best)
                val keys = listOf("daily.streak", "daily.best_streak")
                for ((value, key) in numbers.zip(keys)) {
                    Column(Modifier.weight(1f), horizontalAlignment = Alignment.CenterHorizontally) {
                        NumberText(value.toString(), 24.sp)
                        InkText(t(key), 12.sp, color = palette.textMuted, textAlign = TextAlign.Center)
                    }
                }
            }
        }
    }
    RaisedButton(
        t("guess.next"), { vm.open() },
        Modifier.fillMaxWidth().padding(top = 12.dp, bottom = 24.dp), height = 56.dp, size = 22.sp,
    )
}
