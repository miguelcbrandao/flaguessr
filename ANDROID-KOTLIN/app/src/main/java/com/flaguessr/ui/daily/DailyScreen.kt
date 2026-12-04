package com.flaguessr.ui.daily

import android.content.ActivityNotFoundException
import android.content.ClipData
import android.content.ClipboardManager
import android.content.Context
import android.content.Intent
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.interaction.collectIsFocusedAsState
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.RowScope
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Cancel
import androidx.compose.material.icons.filled.Check
import androidx.compose.material.icons.filled.CheckCircle
import androidx.compose.material.icons.filled.Close
import androidx.compose.material.icons.filled.East
import androidx.compose.material.icons.filled.North
import androidx.compose.material.icons.filled.NorthEast
import androidx.compose.material.icons.filled.NorthWest
import androidx.compose.material.icons.filled.Schedule
import androidx.compose.material.icons.filled.Search
import androidx.compose.material.icons.filled.Share
import androidx.compose.material.icons.filled.South
import androidx.compose.material.icons.filled.SouthEast
import androidx.compose.material.icons.filled.SouthWest
import androidx.compose.material.icons.filled.Stars
import androidx.compose.material.icons.filled.West
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.SpanStyle
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.text.withStyle
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.flaguessr.core.Daily
import com.flaguessr.core.DailyCountry
import com.flaguessr.core.formatKm
import com.flaguessr.core.highlight
import com.flaguessr.core.hints
import com.flaguessr.core.points
import com.flaguessr.core.search
import com.flaguessr.core.shareText
import com.flaguessr.core.shownStreak
import com.flaguessr.core.solvedOn
import com.flaguessr.data.DailyStore
import com.flaguessr.ui.LocalLanguage
import com.flaguessr.ui.components.InkText
import com.flaguessr.ui.components.NumberText
import com.flaguessr.ui.components.Panel
import com.flaguessr.ui.components.Pill
import com.flaguessr.ui.components.PressableBox
import com.flaguessr.ui.components.RaisedButton
import com.flaguessr.ui.components.Screen
import com.flaguessr.ui.components.solidShadow
import com.flaguessr.ui.t
import com.flaguessr.ui.theme.FontRole
import com.flaguessr.ui.theme.Theme
import com.flaguessr.ui.theme.assetImage
import kotlin.math.round

private val SIDE = 20.dp
private val CLOSE_SIZE = 38.dp
private val FIELD_HEIGHT = 52.dp
private val ROW_HEIGHT = 46.dp
private val BLOCK_HEIGHT = 34.dp
private val HINT_COLUMNS = listOf(20f, 20f, 20f, 27f)
private val HINT_GAP = 6.dp
private const val BAR_MAX = 60
private const val BAR_MIN = 4
private val DIRECTION_ICONS = mapOf(
    "north" to Icons.Filled.North, "north_east" to Icons.Filled.NorthEast, "east" to Icons.Filled.East,
    "south_east" to Icons.Filled.SouthEast, "south" to Icons.Filled.South,
    "south_west" to Icons.Filled.SouthWest, "west" to Icons.Filled.West, "north_west" to Icons.Filled.NorthWest,
)

/** The daily challenge: the game until today's is finished, then the end screen. */
@Composable
fun DailyScreen(vm: DailyViewModel, store: DailyStore, onHome: () -> Unit) {
    val now = rememberNow()
    LaunchedEffect(Unit) { if (vm.date == null) vm.open() }
    LaunchedEffect(now.toLocalDate()) { vm.checkNewDay() }
    if (vm.date == null) return
    Screen {
        Column(Modifier.weight(1f).fillMaxWidth().padding(horizontal = SIDE)) {
            if (vm.showEnd) EndArea(vm, store, countdownText(now), onHome) else GameArea(vm, onHome)
        }
    }
}

private fun Modifier.cardBorder(color: Color?, shape: RoundedCornerShape, width: Float = 2f): Modifier =
    if (color == null) this else border(width.dp, color, shape)

@Composable
private fun CloseButton(onHome: () -> Unit) {
    val palette = Theme.palette
    val shape = RoundedCornerShape(12.dp)
    PressableBox(
        onClick = onHome, modifier = Modifier.size(CLOSE_SIZE), shape = shape, fill = palette.surface,
        border = palette.cardBorder?.let { BorderStroke(2.dp, it) }, shadowDepth = 3.dp, sink = false, ripple = false,
    ) {
        Icon(Icons.Filled.Close, t("game.leave"), Modifier.size(20.dp), tint = palette.icon)
    }
}

// ---------- Game ----------

@Composable
private fun ColumnScope.GameArea(vm: DailyViewModel, onHome: () -> Unit) {
    val palette = Theme.palette
    val language = LocalLanguage.current
    var query by rememberSaveable { mutableStateOf("") }
    val found = remember(query, vm.guesses, language) {
        search(query, vm.countries.values, language, vm.guesses.toSet())
    }
    val number = minOf(vm.guesses.size + 1, Daily.MAX_TRIES)
    Row(
        Modifier.padding(top = 10.dp, bottom = 14.dp),
        horizontalArrangement = Arrangement.spacedBy(10.dp), verticalAlignment = Alignment.CenterVertically,
    ) {
        CloseButton(onHome)
        InkText(t("daily.try", "n" to number), 21.sp, Modifier.weight(1f), role = FontRole.TITLE, textAlign = TextAlign.Center)
        Row(
            Modifier.clip(Pill).background(palette.primary, Pill).cardBorder(palette.cardBorder, RoundedCornerShape(percent = 50))
                .padding(start = 7.dp, end = 11.dp, top = 3.dp, bottom = 3.dp),
            horizontalArrangement = Arrangement.spacedBy(4.dp), verticalAlignment = Alignment.CenterVertically,
        ) {
            Icon(Icons.Filled.Stars, t("daily.points_now"), Modifier.size(17.dp), tint = palette.gold)
            NumberText(t("daily.points", "n" to points(number)), 15.sp, color = palette.onPrimary)
        }
    }
    SearchField(query, { query = it }, enabled = !vm.finished)
    Box(Modifier.weight(1f).fillMaxWidth()) {
        Column(Modifier.fillMaxSize()) {
            HintHeader()
            val answer = vm.countries.getValue(vm.answer)
            val cards = vm.guesses.mapIndexed { i, code -> i + 1 to vm.countries.getValue(code) }.reversed()
            LazyColumn(
                Modifier.weight(1f).fillMaxWidth(),
                verticalArrangement = Arrangement.spacedBy(10.dp),
                contentPadding = PaddingValues(bottom = 24.dp),
            ) {
                items(cards, key = { it.second.code }) { (n, guess) -> GuessCard(n, guess, answer, language) }
            }
        }
        if (found.isNotEmpty()) {
            Suggestions(found, query, language, Modifier.padding(top = 6.dp)) { code ->
                query = ""
                vm.guess(code)
            }
        }
    }
}

@Composable
private fun SearchField(query: String, onChange: (String) -> Unit, enabled: Boolean) {
    val palette = Theme.palette
    val numberFont = Theme.current.fonts.family(FontRole.NUMBER)
    val shape = RoundedCornerShape(16.dp)
    val interaction = remember { MutableInteractionSource() }
    val focused by interaction.collectIsFocusedAsState()
    val style = TextStyle(fontFamily = numberFont, fontWeight = FontWeight.Bold, fontSize = 18.sp, color = palette.textPrimary)
    BasicTextField(
        value = query,
        onValueChange = onChange,
        enabled = enabled,
        singleLine = true,
        textStyle = style,
        cursorBrush = SolidColor(palette.primary),
        interactionSource = interaction,
        keyboardOptions = KeyboardOptions(autoCorrectEnabled = false),
        modifier = Modifier.fillMaxWidth().height(FIELD_HEIGHT)
            .solidShadow(3.dp, palette.shadow, shape)
            .clip(shape)
            .background(palette.surface, shape)
            .border(2.dp, if (focused) palette.primary else palette.cardBorder ?: palette.surface, shape),
        decorationBox = { field ->
            Row(verticalAlignment = Alignment.CenterVertically) {
                Box(Modifier.size(48.dp), contentAlignment = Alignment.Center) {
                    Icon(Icons.Filled.Search, null, Modifier.size(24.dp), tint = palette.textMuted)
                }
                Box(Modifier.weight(1f).padding(end = 8.dp)) {
                    if (query.isEmpty()) Text(t("daily.type"), style = style.copy(color = palette.textMuted), maxLines = 1)
                    field()
                }
                if (query.isNotEmpty()) {
                    IconButton(onClick = { onChange("") }) {
                        Icon(Icons.Filled.Close, t("daily.clear"), Modifier.size(20.dp), tint = palette.textMuted)
                    }
                }
            }
        },
    )
}

@Composable
private fun HintHeader() {
    Row(
        Modifier.fillMaxWidth().padding(start = 14.dp, end = 14.dp, top = 16.dp, bottom = 6.dp),
        horizontalArrangement = Arrangement.spacedBy(HINT_GAP),
    ) {
        val keys = listOf("daily.continent", "daily.border", "daily.language", "daily.distance")
        for ((key, weight) in keys.zip(HINT_COLUMNS)) {
            InkText(
                t(key), 11.sp, Modifier.weight(weight), color = Theme.palette.textMuted, role = FontRole.SMALL,
                textAlign = TextAlign.Center,
            )
        }
    }
}

@Composable
private fun Suggestions(
    found: List<DailyCountry>, query: String, language: String, modifier: Modifier, onPick: (String) -> Unit,
) {
    val theme = Theme.current
    val palette = theme.palette
    val shape = RoundedCornerShape(16.dp)
    val divider = palette.textPrimary.copy(alpha = 0.15f)
    val border = palette.cardBorder?.let { BorderStroke(2.dp, it) } ?: BorderStroke(1.dp, palette.border)
    Column(
        modifier.fillMaxWidth()
            .shadow(10.dp, shape, ambientColor = palette.shadow.copy(alpha = 0.28f), spotColor = palette.shadow.copy(alpha = 0.28f))
            .clip(shape).background(palette.surface, shape).border(border, shape),
    ) {
        found.forEachIndexed { i, country ->
            val (before, bold, after) = highlight(country.name(language), query)
            var row = Modifier.fillMaxWidth().height(ROW_HEIGHT)
            if (i > 0) row = row.drawBehind { drawLine(divider, Offset(0f, 0f), Offset(size.width, 0f), 1.dp.toPx()) }
            Box(row.clickable { onPick(country.code) }.padding(horizontal = 14.dp), contentAlignment = Alignment.CenterStart) {
                Text(
                    buildAnnotatedString {
                        append(before)
                        withStyle(SpanStyle(fontWeight = FontWeight.Bold)) { append(bold) }
                        append(after)
                    },
                    maxLines = 1, overflow = TextOverflow.Ellipsis, fontSize = 19.sp, color = palette.textPrimary,
                    fontFamily = theme.fonts.family(FontRole.TITLE),
                )
            }
        }
    }
}

@Composable
private fun GuessCard(number: Int, guess: DailyCountry, answer: DailyCountry, language: String) {
    val palette = Theme.palette
    val h = hints(guess, answer)
    val solved = h.correct
    val ink = if (solved) palette.onPrimary else palette.textPrimary
    val shape = RoundedCornerShape(16.dp)
    Column(
        Modifier.fillMaxWidth().solidShadow(3.dp, palette.shadow, shape).clip(shape)
            .background(if (solved) palette.correct else palette.surface, shape)
            .cardBorder(palette.cardBorder, shape)
            .padding(start = 12.dp, end = 12.dp, top = 9.dp, bottom = 10.dp),
        verticalArrangement = Arrangement.spacedBy(8.dp),
    ) {
        Row(horizontalArrangement = Arrangement.spacedBy(10.dp), verticalAlignment = Alignment.CenterVertically) {
            InkText(guess.name(language), 19.sp, Modifier.weight(1f), color = ink, role = FontRole.TITLE,
                maxLines = 1, overflow = TextOverflow.Ellipsis)
            NumberText("#$number", 12.sp, color = ink.copy(alpha = 0.7f), bold = false)
        }
        Row(horizontalArrangement = Arrangement.spacedBy(HINT_GAP)) {
            YesNo(HINT_COLUMNS[0], "daily.continent", h.sameContinent, solved)
            YesNo(HINT_COLUMNS[1], "daily.border", h.borders, solved)
            YesNo(HINT_COLUMNS[2], "daily.language", h.sharesLanguage, solved)
            if (solved) {
                Block(HINT_COLUMNS[3], palette.onPrimary.copy(alpha = 0.22f)) {
                    InkText(t("daily.got_it"), 13.sp, color = ink, bold = true, role = FontRole.NUMBER)
                }
            } else {
                val direction = Daily.DIRECTIONS[h.direction]
                val km = formatKm(h.km, t("daily.thousands"))
                Block(HINT_COLUMNS[3], palette.track) {
                    Row(horizontalArrangement = Arrangement.spacedBy(3.dp), verticalAlignment = Alignment.CenterVertically) {
                        NumberText(km, 13.sp, color = ink)
                        Icon(DIRECTION_ICONS.getValue(direction), t("daily.dir.$direction"), Modifier.size(17.dp), tint = ink)
                    }
                }
            }
        }
    }
}

@Composable
private fun RowScope.Block(weight: Float, fill: Color, content: @Composable () -> Unit) {
    Box(
        Modifier.weight(weight).height(BLOCK_HEIGHT).clip(RoundedCornerShape(10.dp)).background(fill),
        contentAlignment = Alignment.Center,
    ) { content() }
}

@Composable
private fun RowScope.YesNo(weight: Float, key: String, yes: Boolean, onCard: Boolean) {
    val palette = Theme.palette
    val (fill, ink) = when {
        onCard -> palette.onPrimary.copy(alpha = 0.22f) to palette.onPrimary
        yes -> palette.correct to palette.onPrimary
        else -> palette.track to palette.textPrimary
    }
    val label = "${t(key)}: ${if (yes) t("daily.yes") else t("daily.no")}"
    Block(weight, fill) {
        Icon(if (yes) Icons.Filled.Check else Icons.Filled.Close, label, Modifier.size(20.dp), tint = ink)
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
        Panel(Modifier.fillMaxWidth(), radius = 20.dp, shadowDepth = 5.dp) {
            Column(Modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(6.dp), horizontalAlignment = Alignment.CenterHorizontally) {
                InkText(if (tries != null) t("daily.answer") else t("daily.answer_was"), 16.sp, color = palette.textMuted)
                val flagShape = RoundedCornerShape(6.dp)
                Image(
                    assetImage("flags/${answer.code.lowercase()}.png"), null,
                    Modifier.padding(vertical = 4.dp).size(150.dp, 100.dp).clip(flagShape).cardBorder(palette.cardBorder, flagShape),
                    contentScale = ContentScale.Crop,
                )
                InkText(answer.name(language), 36.sp, role = FontRole.TITLE, bold = modern, textAlign = TextAlign.Center)
                val pts = t("daily.points", "n" to points(tries))
                Row(
                    Modifier.padding(top = 6.dp).clip(Pill).background(if (tries != null) palette.correct else palette.wrong, Pill)
                        .padding(horizontal = 14.dp, vertical = 5.dp),
                    horizontalArrangement = Arrangement.spacedBy(6.dp), verticalAlignment = Alignment.CenterVertically,
                ) {
                    Icon(if (tries != null) Icons.Filled.CheckCircle else Icons.Filled.Cancel, null, Modifier.size(19.dp), tint = palette.onPrimary)
                    InkText(
                        if (tries != null) "${t("daily.solved", "n" to tries)} · $pts" else "${t("daily.not_solved")} · $pts",
                        17.sp, color = palette.onPrimary,
                    )
                }
            }
        }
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
