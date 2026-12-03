package com.flaguessr.core

import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertFalse
import kotlin.test.assertNotEquals
import kotlin.test.assertTrue

class RushTest {
    @Test
    fun `default duration is one of the choices`() {
        assertTrue(Rush.DEFAULT_DURATION in Rush.DURATIONS)
    }

    @Test
    fun `the clock ends exactly at zero`() {
        val clock = Clock(30)
        tick(clock, 29.9)
        assertFalse(isUp(clock))
        tick(clock, 0.1)
        assertTrue(isUp(clock))
        assertEquals(0.0, clock.left)
    }

    @Test
    fun `a mistake costs the penalty but never goes below zero`() {
        val clock = Clock(30)
        penalize(clock)
        assertEquals((30 - Rush.PENALTY).toDouble(), clock.left)
        tick(clock, clock.left - 2)  // 2 seconds left
        penalize(clock)
        assertEquals(0.0, clock.left)
        assertTrue(isUp(clock))
    }

    @Test
    fun `a round asks every country once`() {
        val countries = makeCountries(6)
        val game = newRush(countries, "flags")
        val asked = countries.map { nextRushCountry(game).code }
        assertEquals(countries.map { it.code }.sorted(), asked.sorted())
    }

    @Test
    fun `a new round never starts with the country just asked`() {
        val game = newRush(makeCountries(3), "flags")
        repeat(200) {
            val before = nextRushCountry(game)
            if (game.remaining.isEmpty()) assertNotEquals(before, nextRushCountry(game))
        }
    }

    @Test
    fun `right answers score points and mistakes cost none`() {
        val game = newRush(makeCountries(10), "flags")
        for (right in listOf(true, false, true, true, false)) {
            nextRushCountry(game)
            val wrong = game.choices.first { it != game.current }
            answer(game, if (right) game.current!! else wrong)
        }
        assertEquals(3, correct(game))
        assertEquals(2, mistakes(game))
        assertEquals(3 * Rush.POINTS_PER_RIGHT, score(game))  // the 2 mistakes take nothing off
    }

    @Test
    fun `the grid shows only the last answers`() {
        val game = newRush(makeCountries(5), "flags")
        game.results = (listOf(false) + List(Rush.SHOWN_RESULTS) { true }).toMutableList()
        assertEquals(List(Rush.SHOWN_RESULTS) { true }, shownResults(game))
    }
}
