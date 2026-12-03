package com.flaguessr.core

import java.io.File
import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertFalse
import kotlin.test.assertTrue

class CountriesTest {
    private val i18n = I18n(testAssets)
    private val countries = loadCountries(testAssets, i18n)
    private val byCode = countries.associateBy { it.code }

    @Test
    fun `capital gaps in the json are fixed in code`() {
        assertEquals("Palikir", byCode.getValue("FM").capital)
        assertEquals("Ngerulmud", byCode.getValue("PW").capital)
    }

    @Test
    fun `outdated capitals in the json are fixed in code`() {
        assertEquals("Astana", byCode.getValue("KZ").capital)
        assertEquals("Gitega", byCode.getValue("BI").capital)
    }

    @Test
    fun `with capitals drops only places without a capital`() {
        val capitals = withCapitals(countries)
        assertTrue(capitals.all { !it.capital.isNullOrEmpty() })
        val dropped = countries.map { it.code }.toSet() - capitals.map { it.code }.toSet()
        assertTrue("AQ" in dropped)
        assertFalse("BR" in dropped)
        assertEquals(countries.size - 7, capitals.size)
    }

    @Test
    fun `every country has a tier`() {
        assertTrue(countries.all { it.tier in TIERS })
    }

    @Test
    fun `each difficulty is only its own tier`() {
        for (tier in TIERS) assertEquals(setOf(tier), forTiers(countries, setOf(tier)).map { it.tier }.toSet())
    }

    @Test
    fun `ticked difficulties add up`() {
        assertEquals(setOf(1, 3), forTiers(countries, setOf(1, 3)).map { it.tier }.toSet())
        assertEquals(countries.size, forTiers(countries, TIERS).size)
    }

    @Test
    fun `default is easy plus medium`() {
        assertEquals(setOf(1, 2), DEFAULT_TIERS)
    }

    @Test
    fun `hard is only the hard countries`() {
        val hard = forTiers(countries, setOf(3)).map { it.code }.toSet()
        assertTrue(listOf("BR", "US", "QA", "KZ").none { it in hard })
        assertTrue("TV" in hard)
    }

    @Test
    fun `every difficulty alone has enough countries for four choices`() {
        for (tier in TIERS) {
            assertTrue(forTiers(countries, setOf(tier)).size >= 4)
            assertTrue(withCapitals(forTiers(countries, setOf(tier))).size >= 4)
        }
    }

    @Test
    fun `every country has one of the five regions`() {
        assertEquals(REGION_NAMES.toSet(), countries.map { it.region }.toSet())
    }

    @Test
    fun `json continents are grouped`() {
        assertEquals("Oceania", byCode.getValue("AU").region)
        assertEquals("Americas", byCode.getValue("US").region)
        assertEquals("Americas", byCode.getValue("MX").region)
        assertEquals("Americas", byCode.getValue("BR").region)
    }

    @Test
    fun `a continent is filtered by the difficulties too`() {
        val pool = gamePool(countries, setOf(1), "Europe")
        assertTrue(pool.isNotEmpty() && pool.all { it.region == "Europe" && it.tier == 1 })
        assertEquals(forRegion(countries, "Europe"), gamePool(countries, TIERS, "Europe"))
    }

    @Test
    fun `no continent means the whole world`() {
        assertEquals(forTiers(countries, setOf(3)), gamePool(countries, setOf(3), null))
    }

    @Test
    fun `every continent has enough for four choices`() {
        for (region in REGION_NAMES) {
            assertTrue(forRegion(countries, region).size >= 4)
            assertTrue(withCapitals(forRegion(countries, region)).size >= 4)
        }
    }

    @Test
    fun `every country has a flag png`() {
        val missing = countries.map { it.code }.filter { !File(ASSETS_DIR, "flags/${it.lowercase()}.png").exists() }
        assertEquals(emptyList(), missing)
    }

    @Test
    fun `every continent is playable with the default difficulties`() {
        for (region in REGION_NAMES) {
            assertTrue(gamePool(countries, DEFAULT_TIERS, region).size >= 4)
            assertTrue(gamePool(withCapitals(countries), DEFAULT_TIERS, region).size >= 4)
        }
    }
}
