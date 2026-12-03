package com.flaguessr.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Check
import androidx.compose.material.icons.filled.Close
import androidx.compose.material.icons.filled.Palette
import androidx.compose.material.icons.filled.Settings
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import com.flaguessr.core.I18n
import com.flaguessr.core.MODES
import com.flaguessr.core.Preferences
import com.flaguessr.core.ThemeNames
import com.flaguessr.ui.components.ChoiceButton
import com.flaguessr.ui.components.Chip
import com.flaguessr.ui.components.InkText
import com.flaguessr.ui.components.OutlineButton
import com.flaguessr.ui.components.Panel
import com.flaguessr.ui.components.RaisedButton
import com.flaguessr.ui.components.Screen
import com.flaguessr.ui.components.SectionTitle
import com.flaguessr.ui.components.Segment
import com.flaguessr.ui.components.Segmented
import com.flaguessr.ui.components.StyledButton
import com.flaguessr.ui.components.TopIconButton
import com.flaguessr.ui.theme.Dimens
import com.flaguessr.ui.theme.FlaguessrTheme
import com.flaguessr.ui.theme.Theme

/** Temporary (phase 4): every shared component in the 4 themes, until the real screens exist. */
@Composable
fun Gallery(i18n: I18n) {
    var themeIndex by remember { mutableIntStateOf(0) }
    FlaguessrTheme(ThemeNames.ALL[themeIndex]) {
        var tiers by remember { mutableStateOf(setOf(1, 2)) }
        var layout by remember { mutableStateOf(Preferences.LAYOUTS[0]) }
        Screen(topBar = {
            Row(Modifier.fillMaxWidth().padding(12.dp), horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically) {
                InkText("Flaguessr", Dimens.HEADER_SIZE, bold = Theme.isModern)
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    TopIconButton(Icons.Filled.Palette, { themeIndex = (themeIndex + 1) % ThemeNames.ALL.size })
                    TopIconButton(Icons.Filled.Settings, {})
                }
            }
        }) {
            Column(
                Modifier.verticalScroll(rememberScrollState()).width(Dimens.CONTENT_WIDTH).padding(bottom = 24.dp),
                verticalArrangement = Arrangement.spacedBy(Dimens.GAP),
            ) {
                Panel(Modifier.fillMaxWidth()) {
                    Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                        SectionTitle(i18n.t("home.modes"))
                        for (mode in MODES) RaisedButton(i18n.t("mode.$mode"), {}, Modifier.fillMaxWidth())
                    }
                }
                Panel(Modifier.fillMaxWidth(), gradient = true) {
                    InkText(i18n.t("mode.daily"), Dimens.LABEL_SIZE, color = Theme.palette.onPrimary, bold = true)
                }
                OutlineButton(i18n.t("mode.practice"), {}, Modifier.fillMaxWidth())
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    for ((tier, key) in listOf(1 to "easy", 2 to "medium", 3 to "hard")) {
                        Chip(tier in tiers, { tiers = if (tier in tiers) tiers - tier else tiers + tier },
                            Modifier.weight(1f)) { ink ->
                            InkText(i18n.t("difficulty.$key"), 16.sp(), color = ink)
                        }
                    }
                }
                Segmented(44.dp, Modifier.fillMaxWidth()) {
                    for (option in Preferences.LAYOUTS) {
                        Segment(option == layout, { layout = option }) { ink ->
                            InkText(i18n.t("layout.$option"), 16.sp(), color = ink)
                        }
                    }
                }
                val grid = layout == "grid"
                val palette = Theme.palette
                if (grid) {
                    FlowRow(horizontalArrangement = Arrangement.spacedBy(Dimens.GAP),
                        verticalArrangement = Arrangement.spacedBy(Dimens.GAP), maxItemsInEachRow = 2) {
                        ChoiceButton(0, true, {}, text = "Brazil")
                        ChoiceButton(1, true, {}, text = "Heard Island and McDonald Islands",
                            fill = palette.correct, mark = Icons.Filled.Check, revealFlag = "flags/hm.png")
                        ChoiceButton(2, true, {}, text = "Peru", fill = palette.wrong, mark = Icons.Filled.Close,
                            revealFlag = "flags/pe.png")
                        ChoiceButton(3, true, {}, text = "Chile", faded = true)
                    }
                } else {
                    ChoiceButton(0, false, {}, text = "Brazil")
                    ChoiceButton(1, false, {}, text = "Saint Vincent and the Grenadines", fill = palette.correct,
                        mark = Icons.Filled.Check, hintRoom = true, revealFlag = "flags/vc.png")
                    ChoiceButton(2, false, {}, flag = "flags/jp.png", fill = palette.wrong, mark = Icons.Filled.Close,
                        revealText = "Japan")
                    ChoiceButton(3, false, {}, text = "Chile", faded = true)
                }
                StyledButton(i18n.t("settings.delete"), {}, fill = Theme.palette.wrong)
                FlowRow(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                    for (dot in Theme.palette.difficulty) InkText("●", 20.sp(), color = dot)
                }
            }
        }
    }
}

private fun Int.sp() = androidx.compose.ui.unit.TextUnit(this.toFloat(), androidx.compose.ui.unit.TextUnitType.Sp)
