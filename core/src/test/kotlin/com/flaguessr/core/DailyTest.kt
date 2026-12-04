package com.flaguessr.core

import kotlinx.serialization.json.int
import kotlinx.serialization.json.jsonObject
import kotlinx.serialization.json.jsonPrimitive
import kotlinx.serialization.json.Json
import java.time.Duration
import java.time.LocalDate
import java.time.LocalDateTime
import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertFalse
import kotlin.test.assertNull
import kotlin.test.assertSame
import kotlin.test.assertTrue

class DailyTest {
    private val countries = loadDailyCountries(testAssets)
    private val all = countries.values.toList()
    private val schedule = loadSchedule(testAssets)
    private val tiers = Json.parseToJsonElement(testAssets.read("difficulty.json")!!).jsonObject
        .mapValues { it.value.jsonPrimitive.int }
    private val arrow = listOf("↑", "↗", "→", "↘", "↓", "↙", "←", "↖").zip(Daily.DIRECTIONS).toMap()

    private fun codes(found: List<DailyCountry>) = found.map { it.code }

    // ---------- Data ----------

    @Test
    fun `the guessable countries are the UN members plus Vatican and Palestine`() {
        assertEquals(195, countries.size)
        assertTrue(countries.keys.containsAll(setOf("VA", "PS")))
        assertTrue(setOf("XK", "TW", "HK", "PR", "GU", "BV").none { it in countries })
    }

    @Test
    fun `every country has what the hints need`() {
        for (c in all) {
            assertTrue(c.names["en"]!!.isNotEmpty() && c.names["pt"]!!.isNotEmpty() && c.languages.isNotEmpty(), c.code)
            assertTrue(c.continent in REGION_NAMES, c.code)
            assertTrue(countries.keys.containsAll(c.borders), c.code)
            assertTrue(c.lat in -90.0..90.0 && c.lon in -180.0..180.0, c.code)
        }
    }

    @Test
    fun `borders go both ways`() {
        for (c in all) for (other in c.borders) assertTrue(c.code in countries.getValue(other).borders, "${c.code} $other")
    }

    // ---------- Search ----------

    @Test
    fun `search ignores accents case and punctuation`() {
        assertEquals("CO", codes(search("COLOMBIA", all, "pt", emptySet()))[0])  // Colômbia
        assertTrue("CI" in codes(search("cote d ivoire", all, "en", emptySet())))  // alias Cote d'Ivoire
        assertTrue("GW" in codes(search("guine bissau", all, "pt", emptySet())))
    }

    @Test
    fun `search finds the start of any word and aliases`() {
        assertTrue("ZA" in codes(search("sul", all, "pt", emptySet())))  // África do Sul
        assertTrue("US" in codes(search("eua", all, "pt", emptySet())))
        assertTrue("NL" in codes(search("holanda", all, "pt", emptySet())))
        assertTrue("US" in codes(search("usa", all, "en", emptySet())))
        assertFalse("ER" in codes(search("ritr", all, "en", emptySet())))  // inside a word doesn't count
    }

    @Test
    fun `names starting with the text come before other words`() {
        val found = codes(search("guin", all, "pt", emptySet()))
        assertEquals(listOf("GN", "GW", "GQ"), found.take(3))  // Guiné, Guiné-Bissau, Guiné Equatorial
        assertTrue("PG" in found)  // Papua-Nova Guiné, after them
    }

    @Test
    fun `search leaves out guessed countries and stops at the limit`() {
        assertFalse("BR" in codes(search("bra", all, "pt", setOf("BR"))))
        assertEquals(Daily.MAX_SUGGESTIONS, search("a", all, "en", emptySet()).size)
        assertEquals(emptyList(), search("   ", all, "en", emptySet()))
    }

    @Test
    fun `the typed part is highlighted in the name`() {
        assertEquals(Triple("", "Colô", "mbia"), highlight("Colômbia", "colo"))
        assertEquals(Triple("África do ", "Sul", ""), highlight("África do Sul", "sul"))
        assertEquals(Triple("", "", "Estados Unidos"), highlight("Estados Unidos", "eua"))
    }

    // ---------- Hints ----------

    @Test
    fun `distance and direction to Peru`() {
        val cases = listOf(
            Triple("FR", 10250, "↙"), Triple("BR", 3170, "←"), Triple("MX", 4260, "↘"), Triple("CO", 1880, "↓"),
            Triple("CR", 2560, "↓"), Triple("CG", 10160, "←"), Triple("KR", 16310, "→"),
        )
        for ((code, km, expected) in cases) {
            val h = hints(countries.getValue(code), countries.getValue("PE"))
            assertEquals(km, h.km, code)
            assertEquals(arrow.getValue(expected), Daily.DIRECTIONS[h.direction], code)
        }
    }

    @Test
    fun `the yes no hints`() {
        val brazil = countries.getValue("BR")
        val peru = countries.getValue("PE")
        val portugal = countries.getValue("PT")
        assertTrue(hints(brazil, peru).sameContinent && hints(brazil, peru).borders)
        assertFalse(hints(brazil, peru).sharesLanguage)  // Portuguese vs Spanish/Quechua/Aymara
        assertTrue(hints(portugal, brazil).sharesLanguage)
        assertFalse(hints(portugal, brazil).sameContinent || hints(portugal, brazil).borders)
    }

    @Test
    fun `the right country is marked correct`() {
        assertTrue(hints(countries.getValue("PE"), countries.getValue("PE")).correct)
    }

    @Test
    fun `distances are written in the app language`() {
        assertEquals("1.890 km", formatKm(1890, "."))
        assertEquals("1,890 km", formatKm(1890, ","))
        assertEquals("980 km", formatKm(980, "."))
    }

    // ---------- Schedule ----------

    @Test
    fun `a date always gives the same country`() {
        val day = dayIndex(LocalDate.of(2027, 3, 14))
        assertEquals(answerOf(day, schedule), answerOf(dayIndex(LocalDate.of(2027, 3, 14)), loadSchedule(testAssets)))
        assertEquals(0, dayIndex(Daily.LAUNCH))
        assertEquals(1, dayIndex(Daily.LAUNCH.plusDays(1)))
        assertEquals(0, dayIndex(Daily.LAUNCH.minusDays(3)))
    }

    @Test
    fun `each date gives the same country as the Python app`() {
        val python = mapOf(
            "2026-12-02" to "HR", "2026-12-03" to "KE", "2027-01-01" to "BG",
            "2027-03-14" to "IQ", "2028-02-29" to "KZ", "2030-06-15" to "GE",
        )
        for ((date, code) in python) assertEquals(code, answerOf(dayIndex(LocalDate.parse(date)), schedule), date)
    }

    @Test
    fun `no country repeats within a cycle`() {
        val answers = countries.keys.filter { (tiers[it] ?: 3) in setOf(1, 2) }
        val size = answers.size
        assertTrue(schedule.size >= 3 * 365)
        for (start in 0..schedule.size - size step size) {
            assertEquals(answers.sorted(), schedule.subList(start, start + size).sorted())
        }
    }

    @Test
    fun `every answer can be guessed`() {
        assertTrue(countries.keys.containsAll(schedule))
    }

    @Test
    fun `the next country comes at local midnight`() {
        assertEquals(Duration.ofSeconds(30), timeToNext(LocalDateTime.of(2026, 12, 2, 23, 59, 30)))
    }

    // ---------- One day ----------

    @Test
    fun `points go down with each try`() {
        assertEquals(Daily.POINTS, (1..Daily.MAX_TRIES).map { points(it) })
        assertEquals(1200, points(1))
        assertEquals(1000, points(3))
        assertEquals(750, points(4))
        assertEquals(50, points(Daily.MAX_TRIES))
        assertEquals(0, points(null))
    }

    @Test
    fun `the game ends on the answer or after the last try`() {
        val wrong = schedule.take(20).filter { it != "PE" }.take(Daily.MAX_TRIES)
        assertFalse(isFinished(wrong.take(Daily.MAX_TRIES - 1), "PE"))
        assertTrue(isFinished(wrong, "PE"))
        assertNull(solvedOn(wrong, "PE"))
        assertTrue(isFinished(listOf("BR", "PE"), "PE"))
        assertEquals(2, solvedOn(listOf("BR", "PE"), "PE"))
    }

    @Test
    fun `progress comes back on the same day only`() {
        assertEquals(listOf("BR", "CO"), todaysGuesses(5, listOf("BR", "CO"), 5))
        assertEquals(emptyList(), todaysGuesses(5, listOf("BR", "CO"), 6))
        assertEquals(emptyList(), todaysGuesses(null, emptyList(), 0))
    }

    @Test
    fun `sharing never shows the country`() {
        val text = shareText(122, listOf("FR", "BR", "PE"), "PE", countries)
        assertEquals(listOf("Flaguessr #123 · 3/12", "🟥🟥🟥↙️", "🟩🟩🟥⬅️", "🟩🟩🟩🎯"), text.lines())
        assertFalse("Peru" in text)
        assertTrue(shareText(0, listOf("BR"), "PE", countries).startsWith("Flaguessr #1 · X/12"))
    }

    // ---------- Streak ----------

    @Test
    fun `a solve on the next day grows the streak`() {
        val stats = addResult(addResult(Stats(), 10, 3), 11, 5)
        assertEquals(2, stats.streak)
        assertEquals(2, stats.bestStreak)
        assertEquals(2, stats.played)
        assertEquals(1, stats.solves[2])
        assertEquals(1, stats.solves[4])
    }

    @Test
    fun `a failed day resets the streak but keeps the best`() {
        val stats = addResult(addResult(addResult(Stats(), 10, 3), 11, 5), 12, null)
        assertEquals(0, stats.streak)
        assertEquals(2, stats.bestStreak)
        assertEquals(1, stats.solves[Daily.MAX_TRIES])
    }

    @Test
    fun `a skipped day resets the streak`() {
        val stats = addResult(Stats(), 10, 3)
        assertEquals(1, shownStreak(stats, 11))
        assertEquals(0, shownStreak(stats, 12))  // day 11 went by without a solve
        assertEquals(1, addResult(stats, 12, 2).streak)
    }

    @Test
    fun `a day counts only once`() {
        val stats = addResult(Stats(), 10, 3)
        assertSame(stats, addResult(stats, 10, 1))
    }
}
