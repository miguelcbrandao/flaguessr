package com.flaguessr.ui.setup

import com.flaguessr.core.Country
import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertFalse
import kotlin.test.assertNull
import kotlin.test.assertTrue

class SetupStateTest {
    // Oceania has 3 easy countries (too few for 4 options) and 20 medium ones.
    private val countries =
        (1..3).map { Country("Easy $it", "E$it", tier = 1, region = "Oceania") } +
            (1..20).map { Country("Medium $it", "M$it", tier = 2, region = "Oceania") } +
            (1..30).map { Country("Hard $it", "H$it", tier = 3, region = "Europe") }

    @Test
    fun `the last ticked difficulty can't be unticked`() {
        val state = SetupState("flags")
        assertTrue(state.toggleTier(2, countries))
        assertFalse(state.toggleTier(1, countries))
        assertEquals(setOf(1), state.tiers)
    }

    @Test
    fun `a continent left with too few countries goes back to the world`() {
        val state = SetupState("flags")
        state.pickRegion("Oceania", countries)
        state.toggleTier(2, countries)
        assertNull(state.region)
    }

    @Test
    fun `a count as big as the pool becomes All`() {
        val state = SetupState("flags")
        state.pickCount(20)
        state.pickRegion("Oceania", countries)  // 23 easy + medium: 20 still fits
        assertEquals(20, state.count)
        state.toggleTier(1, countries)  // 20 medium only
        assertNull(state.count)
    }

    @Test
    fun `rush settings have no count and no lives`() {
        val state = SetupState("capitals")
        state.rush = true
        state.duration = 90
        val settings = state.settings()
        assertEquals(90, settings.rush)
        assertNull(settings.flagCount)
        assertTrue(settings.unlimitedLives)
        assertEquals("best.capitals.2.rush90", settings.recordKey)
    }
}
