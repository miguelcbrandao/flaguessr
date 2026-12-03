package com.flaguessr.core

import java.time.LocalDate
import java.time.temporal.ChronoUnit

/** When to ask for a Play Store review. Pure rules; the app stores the state. */
object Review {
    const val MIN_GAMES = 5
    const val ASK_INTERVAL_DAYS = 15L
    const val MAX_ASKS = 3  // Play never tells the app whether the player rated, so stop after a few
    const val GOOD_DAILY_TRIES = 3  // solved on one of the first tries
    const val GOOD_DAILY_SOLVES = 2  // not on the very first solved day
}

fun mayAsk(gamesFinished: Int, asks: Int, lastAsk: LocalDate?, today: LocalDate): Boolean {
    if (gamesFinished < Review.MIN_GAMES || asks >= Review.MAX_ASKS) return false
    return lastAsk == null || ChronoUnit.DAYS.between(lastAsk, today) >= Review.ASK_INTERVAL_DAYS
}

/** A first record doesn't count: the player should already know the game. */
fun beatPreviousRecord(won: Boolean, previousBest: Int?, score: Int): Boolean =
    won && previousBest != null && score > previousBest

/** `solves` counts today's too; this moment asks only once. */
fun goodDaily(tries: Int?, solves: Int, askedBefore: Boolean): Boolean =
    !askedBefore && tries != null && tries <= Review.GOOD_DAILY_TRIES && solves >= Review.GOOD_DAILY_SOLVES
