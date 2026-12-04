package com.flaguessr.core

import kotlin.random.Random

const val CHOICES_COUNT = 4

val MODES = listOf("flags", "capitals", "match")

enum class AnswerField {
    NAME, CAPITAL;

    fun of(country: Country): String? = if (this == NAME) country.name else country.capital
}

val ANSWER_FIELDS = mapOf("flags" to AnswerField.NAME, "capitals" to AnswerField.CAPITAL, "match" to AnswerField.NAME)

const val SHORT_GAME_LIMIT = 50
const val SHORT_GAME_LIVES = 3
const val LONG_GAME_LIVES = 5
const val ALL_FLAGS_LIVES = 7

/** flagCount null = the "All" option. */
fun startingLives(flagCount: Int?): Int = when {
    flagCount == null -> ALL_FLAGS_LIVES
    flagCount < SHORT_GAME_LIMIT -> SHORT_GAME_LIVES
    else -> LONG_GAME_LIVES
}

data class Mistake(val asked: Country, val picked: Country, val mode: String)

class Game(
    var remaining: MutableList<Country>,
    var current: Country?,
    var score: Int,
    var lives: Int?,
    val total: Int,
    val pool: List<Country> = emptyList(),
    var choices: List<Country> = emptyList(),
    var mode: String = "flags",
    val modes: MutableList<String> = mutableListOf(),
    val mistakes: MutableList<Mistake> = mutableListOf(),
    var results: MutableList<Boolean> = mutableListOf(),
    val rng: Random = Random.Default,
) {
    val answerField: AnswerField get() = ANSWER_FIELDS.getValue(mode)
}

fun newGame(
    countries: List<Country>, unlimitedLives: Boolean = false, flagCount: Int? = null,
    mode: String = "flags",
): Game {
    var remaining = countries.shuffled()
    if (flagCount != null) remaining = remaining.take(flagCount)
    val lives = if (unlimitedLives) null else startingLives(flagCount)
    return Game(
        remaining = remaining.toMutableList(), current = null, score = 0, lives = lives,
        total = remaining.size, pool = countries.toList(), mode = mode,
    )
}

/** Questions as (mode, country), each asked in its own mode, no lives.
 *  The same seed gives the same order and options. */
fun newMixedGame(questions: List<Pair<String, Country>>, pool: List<Country>, seed: String? = null): Game {
    val rng = if (seed == null) Random.Default else Random(seed.hashCode())
    val shuffled = questions.shuffled(rng)
    return Game(
        remaining = shuffled.map { it.second }.toMutableList(), current = null, score = 0, lives = null,
        total = shuffled.size, pool = pool.toList(), modes = shuffled.map { it.first }.toMutableList(),
        rng = rng,
    )
}

fun nextCountry(game: Game): Country? {
    if (game.remaining.isEmpty()) return null
    val country = game.remaining.removeAt(game.remaining.lastIndex)
    game.current = country
    if (game.modes.isNotEmpty()) game.mode = game.modes.removeAt(game.modes.lastIndex)
    game.choices = makeChoices(country, game.pool, game.answerField, game.rng)
    return country
}

/** Never two options with the same text (Jamaica and Norfolk Island share "Kingston"). */
fun makeChoices(
    correct: Country, pool: List<Country>, answerField: AnswerField = AnswerField.NAME,
    rng: Random = Random.Default,
): List<Country> {
    val seen = mutableSetOf(answerField.of(correct))
    val others = pool.filter { country ->
        val text = answerField.of(country)
        !text.isNullOrEmpty() && seen.add(text)
    }
    val wrong = others.shuffled(rng).take(CHOICES_COUNT - 1)
    val position = rng.nextInt(wrong.size + 1)
    return wrong.take(position) + correct + wrong.drop(position)
}

fun answer(game: Game, choice: Country): Boolean {
    val current = game.current!!
    val correct = choice.code == current.code
    if (correct) {
        answerRight(game)
    } else {
        answerWrong(game)
        game.mistakes.add(Mistake(current, choice, game.mode))
    }
    game.results.add(correct)
    return correct
}

/** Counting the one on screen. */
fun flagsShown(game: Game): Int = game.total - game.remaining.size

fun answerRight(game: Game) {
    game.score += 10
}

fun answerWrong(game: Game) {
    game.score -= 5
    game.lives = game.lives?.minus(1)
    if (game.score < 0) game.score = 0
}

fun outOfLives(game: Game): Boolean = game.lives == 0

fun isOver(game: Game): Boolean = outOfLives(game) || game.remaining.isEmpty()

/** Losing the last life on the last flag is a loss. */
fun isWon(game: Game): Boolean = game.remaining.isEmpty() && !outOfLives(game)
