package com.flaguessr.core

import kotlin.random.Random
import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertNotEquals
import kotlin.test.assertSame

class CountryGuessTest {
    @Test
    fun `points are the daily's divided by ten`() {
        assertEquals(listOf(120, 110, 100, 75, 60, 50, 40, 30, 20, 15, 10, 5), CountryGuess.POINTS)
        assertEquals(120, guessPoints(1))
        assertEquals(5, guessPoints(Daily.MAX_TRIES))
        assertEquals(0, guessPoints(null))
    }

    @Test
    fun `the answers are the daily's, once each`() {
        assertEquals(listOf("PE", "BR", "FR"), guessAnswers(listOf("PE", "BR", "PE", "FR", "BR")))
    }

    @Test
    fun `a list with a country left is kept, an empty one is shuffled anew`() {
        val answers = (1..20).map { "C$it" }
        val kept = listOf("C3")
        assertSame(kept, deckOrNew(kept, answers, null, Random(1)))
        val deck = deckOrNew(emptyList(), answers, null, Random(1))
        assertEquals(answers.toSet(), deck.toSet())
        assertEquals(answers.size, deck.size)
    }

    @Test
    fun `a new list never starts with the country just played`() {
        val answers = (1..5).map { "C$it" }
        repeat(200) { seed ->
            val deck = deckOrNew(emptyList(), answers, "C2", Random(seed))
            assertNotEquals("C2", deck.last())
            assertEquals(answers.toSet(), deck.toSet())
        }
        assertEquals(listOf("C1"), deckOrNew(emptyList(), listOf("C1"), "C1", Random(0)))
    }

    @Test
    fun `a miss ends the streak and the best stays`() {
        var s = GuessStreak()
        s = addGuessResult(s, true)
        s = addGuessResult(s, true)
        assertEquals(GuessStreak(2, 2), s)
        s = addGuessResult(s, false)
        assertEquals(GuessStreak(0, 2), s)
        s = addGuessResult(s, true)
        assertEquals(GuessStreak(1, 2), s)
    }
}
