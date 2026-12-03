package com.flaguessr.core

import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertNotEquals

class ProgressTest {
    @Test
    fun `progress and mistakes are stored apart`() {
        assertNotEquals(PROGRESS_PREFIX, MISTAKES_PREFIX)
    }

    @Test
    fun `encode and decode give back the same codes`() {
        val codes = setOf("BR", "FR", "JP")
        assertEquals(codes, decode(encode(codes)))
    }

    @Test
    fun `nothing stored means nothing known`() {
        assertEquals(emptySet(), decode(null))
        assertEquals(emptySet(), decode(""))
        assertEquals(emptySet(), decode(encode(emptySet())))
    }

    @Test
    fun `counts per continent and world`() {
        val countries = listOf(
            Country("Brazil", "BR", region = "Americas"),
            Country("Chile", "CL", region = "Americas"),
            Country("France", "FR", region = "Europe"),
        )
        val counts = regionProgress(countries, setOf("BR", "FR"))
        assertEquals(2 to 3, counts[null])
        assertEquals(1 to 2, counts["Americas"])
        assertEquals(1 to 1, counts["Europe"])
        assertEquals(0 to 0, counts["Asia"])
        assertEquals(setOf<String?>(null) + REGION_NAMES, counts.keys)
    }

    @Test
    fun `codes from another mode or unknown do not count`() {
        val countries = listOf(Country("Brazil", "BR", region = "Americas"))
        assertEquals(0 to 1, regionProgress(countries, setOf("XX"))[null])
    }
}
