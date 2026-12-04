package com.flaguessr.ui.theme

import com.flaguessr.core.GUESS
import com.flaguessr.core.MODES
import com.flaguessr.core.REGION_NAMES
import com.flaguessr.core.ThemeNames
import java.io.File
import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertTrue

class ThemeTest {
    private val assets = File("src/main/assets")

    @Test
    fun `there is a palette for every theme name`() {
        assertEquals(ThemeNames.ALL.toSet(), THEMES.keys)
    }

    @Test
    fun `every theme is complete`() {
        for ((name, palette) in THEMES) {
            assertTrue(File(assets, palette.background).exists(), name)
            assertTrue(palette.faded > 0 && palette.faded < 1, name)
            assertEquals(MODES.toSet() + GUESS, palette.modeColors.keys, name)
            assertEquals(REGION_NAMES.toSet(), palette.regionColors.keys, name)
            assertEquals(3, palette.difficulty.size, name)
        }
    }

    @Test
    fun `a color with opacity keeps its hue`() {
        val soft = c("#2459E8", 0.14)
        assertEquals(c("#2459E8").copy(alpha = 0.14f), soft)
    }
}
