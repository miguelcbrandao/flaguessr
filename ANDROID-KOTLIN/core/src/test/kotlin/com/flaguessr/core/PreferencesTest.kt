package com.flaguessr.core

import kotlin.test.Test
import kotlin.test.assertEquals

class PreferencesTest {
    @Test
    fun `default speed keeps the old half second`() {
        assertEquals(0.5, Preferences.FEEDBACK_SPEEDS[Preferences.DEFAULT_FEEDBACK])
    }

    @Test
    fun `speeds get slower in order`() {
        val seconds = Preferences.FEEDBACK_SPEEDS.values.toList()
        assertEquals(seconds.sorted(), seconds)
    }
}
