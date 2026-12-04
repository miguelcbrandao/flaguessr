package com.flaguessr.core

import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertTrue

class TextFitTest {
    private val i18n = I18n(testAssets)

    @Test
    fun `a short name keeps the full size`() {
        assertEquals(18, fitSize("Brazil", 140, 2, 18, 15))
    }

    @Test
    fun `a long name shrinks but never below the minimum`() {
        assertEquals(16, fitSize("Heard & McDonald Islands", 140, 2, 18, 12))
        assertEquals(15, fitSize("A very very long name that cannot fit anywhere at all", 140, 2, 18, 15))
    }

    @Test
    fun `a word longer than a line breaks inside`() {
        assertEquals(2, wrappedLines("Jayawardenepura", 10))
        assertEquals(1, wrappedLines("Sri Jayawardenepura Kotte", 30))
    }

    @Test
    fun `every answer fits its button at the minimum size`() {
        for (language in LANGUAGES.keys) {
            val countries = loadCountries(testAssets, i18n, language)
            val texts = countries.map { it.name } + withCapitals(countries).map { it.capital!! }
            for ((width, size) in listOf(
                TextFit.GRID_LABEL_WIDTH to TextFit.GRID_CHOICE_MIN_SIZE,
                TextFit.LIST_LABEL_WIDTH to TextFit.CHOICE_MIN_SIZE,
            )) {
                val lineChars = (width / (TextFit.CHAR_WIDTH * size)).toInt()
                for (text in texts) assertTrue(wrappedLines(text, lineChars) <= TextFit.CHOICE_MAX_LINES, text)
            }
        }
    }

    @Test
    fun `hearts shrink only when they no longer fit`() {
        assertEquals(TextFit.HEART_SIZE, heartSize(7))
        assertTrue(heartSize(20) < TextFit.HEART_SIZE)
    }

    @Test
    fun `every style has both brightnesses and old names still load`() {
        assertEquals(setOf("classic_light", "classic_dark", "modern_light", "modern_dark"), ThemeNames.ALL.toSet())
        assertEquals("classic_dark", resolveTheme("dark"))
        assertEquals("classic_light", resolveTheme("classic"))
        assertEquals(ThemeNames.DEFAULT, resolveTheme("no-such-theme"))
        assertEquals(ThemeNames.DEFAULT, resolveTheme(null))
        for (name in ThemeNames.ALL) assertTrue("style.${styleOf(name)}" in i18n.read(DEFAULT_LANGUAGE, "ui"))
    }
}
