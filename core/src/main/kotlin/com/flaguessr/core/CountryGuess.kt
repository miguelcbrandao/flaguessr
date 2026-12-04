package com.flaguessr.core

import kotlin.random.Random

/** Country Guess: the daily challenge's game, one country after another from a saved shuffled list. */
const val GUESS = "guess"

object CountryGuess {
    val POINTS = Daily.POINTS.map { it / 10 }
}

/** Points for solving on try `tries` (1-12); null = not solved. */
fun guessPoints(tries: Int?): Int = if (tries != null && tries > 0) CountryGuess.POINTS[tries - 1] else 0

/** The countries it asks: the daily's answers, once each. */
fun guessAnswers(schedule: List<String>): List<String> = schedule.distinct()

/** The saved list while it has a country left, else a new shuffle. The country asked is the last one;
 *  a new list never starts with the country just played. */
fun deckOrNew(deck: List<String>, answers: List<String>, last: String?, random: Random): List<String> {
    if (deck.isNotEmpty()) return deck
    val shuffled = answers.shuffled(random).toMutableList()
    if (shuffled.size > 1 && shuffled.last() == last) {
        shuffled[shuffled.lastIndex] = shuffled[0]
        shuffled[0] = last
    }
    return shuffled
}

data class GuessStreak(val streak: Int = 0, val best: Int = 0)

/** A solve grows the streak, a miss ends it. */
fun addGuessResult(streak: GuessStreak, solved: Boolean): GuessStreak {
    val now = if (solved) streak.streak + 1 else 0
    return GuessStreak(now, maxOf(streak.best, now))
}
