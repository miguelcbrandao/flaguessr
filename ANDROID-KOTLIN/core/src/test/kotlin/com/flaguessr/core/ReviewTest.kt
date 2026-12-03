package com.flaguessr.core

import java.time.LocalDate
import kotlin.test.Test
import kotlin.test.assertFalse
import kotlin.test.assertTrue

class ReviewTest {
    private val today = LocalDate.of(2026, 12, 1)
    private val interval = Review.ASK_INTERVAL_DAYS

    @Test
    fun `asks only after enough finished games`() {
        assertFalse(mayAsk(Review.MIN_GAMES - 1, 0, null, today))
        assertTrue(mayAsk(Review.MIN_GAMES, 0, null, today))
    }

    @Test
    fun `waits the whole interval between asks`() {
        assertFalse(mayAsk(Review.MIN_GAMES, 1, today.minusDays(interval - 1), today))
        assertTrue(mayAsk(Review.MIN_GAMES, 1, today.minusDays(interval), today))
    }

    @Test
    fun `stops after the last allowed ask`() {
        val longAgo = today.minusDays(10 * interval)
        assertTrue(mayAsk(Review.MIN_GAMES, Review.MAX_ASKS - 1, longAgo, today))
        assertFalse(mayAsk(Review.MIN_GAMES, Review.MAX_ASKS, longAgo, today))
    }

    @Test
    fun `only a win that beats an earlier record counts`() {
        assertTrue(beatPreviousRecord(true, 100, 110))
        assertFalse(beatPreviousRecord(true, 100, 100))  // a tie isn't a new record
        assertFalse(beatPreviousRecord(true, null, 110))  // the first record
        assertFalse(beatPreviousRecord(false, 100, 110))  // a lost game
    }

    @Test
    fun `a good daily is a quick solve after the first solved day`() {
        assertTrue(goodDaily(Review.GOOD_DAILY_TRIES, Review.GOOD_DAILY_SOLVES, false))
        assertFalse(goodDaily(Review.GOOD_DAILY_TRIES + 1, Review.GOOD_DAILY_SOLVES, false))
        assertFalse(goodDaily(1, Review.GOOD_DAILY_SOLVES - 1, false))  // the first solved day
        assertFalse(goodDaily(null, Review.GOOD_DAILY_SOLVES, false))  // not solved
    }

    @Test
    fun `the daily moment asks only once`() {
        assertFalse(goodDaily(1, Review.GOOD_DAILY_SOLVES + 5, true))
    }
}
