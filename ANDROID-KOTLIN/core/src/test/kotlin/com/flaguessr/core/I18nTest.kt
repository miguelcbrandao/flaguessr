package com.flaguessr.core

import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertNull
import kotlin.test.assertTrue

class I18nTest {
    private val i18n = I18n(testAssets)
    private val otherLanguages = LANGUAGES.keys - DEFAULT_LANGUAGE
    private val english = i18n.read(DEFAULT_LANGUAGE, "ui")

    private fun placeholders(text: String) = Regex("""\{(\w+)\}""").findAll(text).map { it.groupValues[1] }.toSet()

    @Test
    fun `every language has exactly the english keys`() {
        for (code in otherLanguages) assertEquals(english.keys, i18n.read(code, "ui").keys, code)
    }

    @Test
    fun `translations keep the same placeholders`() {
        for (code in otherLanguages) for ((key, text) in i18n.read(code, "ui")) {
            assertEquals(placeholders(english.getValue(key)), placeholders(text), "$code $key")
        }
    }

    @Test
    fun `every mode has its texts and answer field`() {
        for (mode in MODES) {
            for (family in listOf("mode", "noun", "count_question", "count_all")) assertTrue("$family.$mode" in english)
            assertTrue(mode in ANSWER_FIELDS)
        }
    }

    @Test
    fun `every language folder is listed`() {
        val folders = ASSETS_DIR.resolve("i18n").listFiles()!!.filter { it.isDirectory }.map { it.name }.toSet()
        assertEquals(LANGUAGES.keys, folders)
    }

    @Test
    fun `t fills placeholders and translates`() {
        assertEquals("Best: 340", i18n.t("game.best", "best" to 340))
        i18n.setLanguage("pt")
        assertEquals("Recorde: 340", i18n.t("game.best", "best" to 340))
    }

    @Test
    fun `a missing key shows itself`() {
        assertEquals("no.such.key", i18n.t("no.such.key"))
    }

    @Test
    fun `an unknown language falls back to english`() {
        i18n.setLanguage("xx")
        assertEquals(DEFAULT_LANGUAGE, i18n.language)
        assertEquals("Game over", i18n.t("game.over"))
    }

    @Test
    fun `the phones first known language wins`() {
        assertEquals("pt", deviceLanguage(listOf("pt", "en")))
        assertEquals("pt", deviceLanguage(listOf("de", "pt")))
    }

    @Test
    fun `no known language means english`() {
        assertEquals(DEFAULT_LANGUAGE, deviceLanguage(listOf("de", "fr")))
        assertEquals(DEFAULT_LANGUAGE, deviceLanguage(emptyList()))
    }

    @Test
    fun `every country has a translated name`() {
        val codes = loadCountries(testAssets, i18n).map { it.code }.toSet()
        for (code in otherLanguages) assertEquals(codes, i18n.read(code, "countries").keys, code)
    }

    @Test
    fun `capitals file covers every capital if present`() {
        val asked = withCapitals(loadCountries(testAssets, i18n)).map { it.code }.toSet()
        for (code in otherLanguages) {
            val capitals = i18n.read(code, "capitals")
            if (capitals.isEmpty()) continue  // no translation yet: capitals show in English
            val translated = capitals.filterValues { it.isNotEmpty() }.keys
            assertEquals(emptySet(), asked - translated, code)
        }
    }

    @Test
    fun `translated countries keep codes tiers and regions`() {
        val english = loadCountries(testAssets, i18n)
        val portuguese = loadCountries(testAssets, i18n, "pt")
        assertEquals(english.map { Triple(it.code, it.tier, it.region) }, portuguese.map { Triple(it.code, it.tier, it.region) })
        assertEquals("Brasil", portuguese.first { it.code == "BR" }.name)
    }

    @Test
    fun `places without a capital stay without one`() {
        assertNull(loadCountries(testAssets, i18n, "pt").first { it.code == "AQ" }.capital)
    }

    @Test
    fun `no two countries share a name`() {
        for (code in LANGUAGES.keys) {
            val names = loadCountries(testAssets, i18n, code).map { it.name }
            assertEquals(names.size, names.toSet().size, code)
        }
    }

    @Test
    fun `capitals are one short name`() {
        for (code in LANGUAGES.keys) for (country in withCapitals(loadCountries(testAssets, i18n, code))) {
            assertTrue(country.capital!!.length <= 30 && "(" !in country.capital, "$code ${country.code}")
        }
    }
}
