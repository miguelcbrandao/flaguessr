package com.flaguessr.core

import kotlin.math.max
import kotlin.math.round

/** Time Rush: answer until the clock runs out. Pure rules; the screen ticks the clock. */
object Rush {
    val DURATIONS = listOf(30, 60, 90)
    const val DEFAULT_DURATION = 60
    const val PENALTY = 3  // seconds a mistake costs (never points)
    const val POINTS_PER_RIGHT = 10  // like Classic
    const val SHOWN_RESULTS = 30  // the end screen's grid
}

class Clock(val duration: Int) {
    var left: Double = duration.toDouble()
}

fun tick(clock: Clock, seconds: Double) {
    // Rounded: float leftovers like 1e-15 would keep the clock from ever ending.
    clock.left = max(0.0, round((clock.left - seconds) * 1e6) / 1e6)
}

fun penalize(clock: Clock) = tick(clock, Rush.PENALTY.toDouble())

fun isUp(clock: Clock): Boolean = clock.left <= 0

/** No lives and no flag count: the questions come in shuffled rounds. */
fun newRush(countries: List<Country>, mode: String): Game =
    Game(remaining = mutableListOf(), current = null, score = 0, lives = null, total = 0,
        pool = countries.toList(), mode = mode)

/** Without repeats until every country was asked, then a new shuffled round
 *  that doesn't start with the one just asked. */
fun nextRushCountry(game: Game): Country {
    if (game.remaining.isEmpty()) {
        val round = game.pool.shuffled(game.rng).toMutableList()
        if (round.size > 1 && round.last() == game.current) {  // nextCountry() takes the last
            round[round.lastIndex] = round[0].also { round[0] = round.last() }
        }
        game.remaining = round
    }
    return nextCountry(game)!!
}

fun correct(game: Game): Int = game.results.count { it }

fun score(game: Game): Int = correct(game) * Rush.POINTS_PER_RIGHT

fun mistakes(game: Game): Int = game.results.size - correct(game)

fun shownResults(game: Game): List<Boolean> = game.results.takeLast(Rush.SHOWN_RESULTS)
