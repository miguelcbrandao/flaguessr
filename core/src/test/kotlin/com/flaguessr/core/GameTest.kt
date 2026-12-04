package com.flaguessr.core

import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertFalse
import kotlin.test.assertNotEquals
import kotlin.test.assertNull
import kotlin.test.assertTrue

class GameTest {
    private val startingLives = startingLives(null)

    private fun answerRightOnce(game: Game) = answer(game, game.current!!)

    private fun answerWrongOnce(game: Game) = answer(game, game.choices.first { it != game.current })

    @Test
    fun `new game starts at 0 with every flag to play`() {
        val game = newGame(makeCountries(5))
        assertEquals(0, game.score)
        assertNull(game.current)
        assertEquals(5, game.remaining.size)
        assertEquals(5, game.total)
    }

    @Test
    fun `new game does not change the original list`() {
        val countries = makeCountries(5)
        val original = countries.toList()
        val game = newGame(countries)
        nextCountry(game)
        assertEquals(original, countries)
    }

    @Test
    fun `right answer adds 10 and keeps lives`() {
        val game = newGame(makeCountries(20))
        nextCountry(game)
        assertTrue(answer(game, game.current!!))
        assertEquals(10, game.score)
        assertEquals(startingLives, game.lives)
    }

    @Test
    fun `wrong answer removes 5 points and 1 life`() {
        val game = newGame(makeCountries(20))
        nextCountry(game)
        game.score = 20
        val wrong = game.choices.first { it != game.current }
        assertFalse(answer(game, wrong))
        assertEquals(15, game.score)
        assertEquals(startingLives - 1, game.lives)
    }

    @Test
    fun `score never goes below 0`() {
        val game = newGame(makeCountries(5))
        game.score = 3
        answerWrong(game)
        assertEquals(0, game.score)
        answerWrong(game)
        assertEquals(0, game.score)
    }

    @Test
    fun `no lives mode still loses 5 points`() {
        val game = newGame(makeCountries(5), unlimitedLives = true)
        game.score = 20
        answerWrong(game)
        assertEquals(15, game.score)
    }

    @Test
    fun `game not over with 1 life left`() {
        val game = newGame(makeCountries(5))
        nextCountry(game)
        repeat(startingLives - 1) { answerWrong(game) }
        assertEquals(1, game.lives)
        assertFalse(isOver(game))
    }

    @Test
    fun `losing every life ends the game without winning`() {
        val game = newGame(makeCountries(20))
        repeat(startingLives) {
            nextCountry(game)
            answerWrongOnce(game)
        }
        assertEquals(0, game.lives)
        assertTrue(isOver(game))
        assertFalse(isWon(game))
    }

    @Test
    fun `losing last life on last flag is not a win`() {
        val game = newGame(makeCountries(startingLives))
        repeat(startingLives) {
            nextCountry(game)
            answerWrongOnce(game)
        }
        assertTrue(game.remaining.isEmpty())
        assertEquals(0, game.lives)
        assertTrue(isOver(game))
        assertFalse(isWon(game))
    }

    @Test
    fun `no country repeats in a game`() {
        val countries = makeCountries(10)
        val game = newGame(countries)
        val shown = mutableListOf<String>()
        while (game.remaining.isNotEmpty()) shown.add(nextCountry(game)!!.code)
        assertEquals(shown.size, shown.toSet().size)
        assertEquals(countries.map { it.code }.toSet(), shown.toSet())
    }

    @Test
    fun `next country returns null when list is empty`() {
        val game = newGame(makeCountries(1))
        nextCountry(game)
        assertNull(nextCountry(game))
    }

    @Test
    fun `last country ends game only after it is answered`() {
        val game = newGame(makeCountries(2))
        nextCountry(game)
        answerRightOnce(game)
        assertFalse(isOver(game))
        assertFalse(isWon(game))

        nextCountry(game)
        answerRightOnce(game)
        assertTrue(isOver(game))
        assertTrue(isWon(game))
        assertEquals(20, game.score)
    }

    @Test
    fun `wrong answers still win while lives remain`() {
        val game = newGame(makeCountries(2))
        repeat(2) {
            nextCountry(game)
            answerWrongOnce(game)
        }
        assertTrue(isOver(game))
        assertTrue(isWon(game))
    }

    @Test
    fun `no lives mode never ends from wrong answers`() {
        val game = newGame(makeCountries(20), unlimitedLives = true)
        repeat(10) {
            nextCountry(game)
            answerWrongOnce(game)
        }
        assertNull(game.lives)
        assertFalse(isOver(game))
    }

    @Test
    fun `no lives mode ends and wins after the last flag`() {
        val game = newGame(makeCountries(2), unlimitedLives = true)
        nextCountry(game)
        answerWrongOnce(game)
        assertFalse(isOver(game))
        nextCountry(game)
        answerWrongOnce(game)
        assertTrue(isOver(game))
        assertTrue(isWon(game))
    }

    @Test
    fun `flag count keeps only that many flags`() {
        val game = newGame(makeCountries(10), unlimitedLives = true, flagCount = 3)
        assertEquals(3, game.remaining.size)
        assertEquals(3, game.total)
    }

    @Test
    fun `flag count larger than the list uses all flags`() {
        assertEquals(4, newGame(makeCountries(4), unlimitedLives = true, flagCount = 100).total)
    }

    @Test
    fun `flags shown counts the flag on screen`() {
        val game = newGame(makeCountries(5), flagCount = 3)
        assertEquals(0, flagsShown(game))
        nextCountry(game)
        assertEquals(1, flagsShown(game))
        nextCountry(game)
        nextCountry(game)
        assertEquals(3, flagsShown(game))
    }

    @Test
    fun `lives for short games`() {
        assertEquals(3, startingLives(10))
        assertEquals(3, startingLives(25))
        assertEquals(3, startingLives(49))
    }

    @Test
    fun `lives for long games`() {
        assertEquals(5, startingLives(50))
        assertEquals(5, startingLives(100))
        assertEquals(5, startingLives(150))
    }

    @Test
    fun `new game uses lives for its flag count`() {
        assertEquals(3, newGame(makeCountries(60), flagCount = 10).lives)
        assertEquals(5, newGame(makeCountries(60), flagCount = 50).lives)
        assertEquals(7, newGame(makeCountries(60)).lives)
        assertNull(newGame(makeCountries(60), unlimitedLives = true, flagCount = 10).lives)
    }

    @Test
    fun `choices have the correct country exactly once`() {
        val game = newGame(makeCountries(20))
        nextCountry(game)
        assertEquals(CHOICES_COUNT, game.choices.size)
        assertEquals(1, game.choices.count { it == game.current })
    }

    @Test
    fun `choices never repeat`() {
        repeat(50) {
            val game = newGame(makeCountries(20))
            nextCountry(game)
            val codes = game.choices.map { it.code }
            assertEquals(codes.size, codes.toSet().size)
        }
    }

    @Test
    fun `choices exist on the last flag`() {
        val game = newGame(makeCountries(20), flagCount = 2)
        nextCountry(game)
        nextCountry(game)
        assertTrue(game.remaining.isEmpty())
        assertEquals(CHOICES_COUNT, game.choices.size)
    }

    @Test
    fun `correct answer lands in every position`() {
        val countries = makeCountries(20)
        val positions = (1..200).map { makeChoices(countries[0], countries).indexOf(countries[0]) }.toSet()
        assertEquals((0 until CHOICES_COUNT).toSet(), positions)
    }

    @Test
    fun `fewer countries than choices still works`() {
        val countries = makeCountries(2)
        val choices = makeChoices(countries[0], countries)
        assertEquals(2, choices.size)
        assertTrue(countries[0] in choices)
    }

    @Test
    fun `capitals mode options have unique capitals`() {
        val countries = makeCapitalCountries(6)
        repeat(100) {
            val choices = makeChoices(countries[0], countries, AnswerField.CAPITAL)
            val capitals = choices.map { it.capital }
            assertEquals(capitals.size, capitals.toSet().size)
            assertTrue(countries[0] in choices)
        }
    }

    @Test
    fun `capitals mode skips countries without a capital`() {
        val countries = makeCapitalCountries(3) + Country(name = "Nowhere", code = "NW")
        repeat(50) {
            val choices = makeChoices(countries[0], countries, AnswerField.CAPITAL)
            assertTrue(choices.all { !it.capital.isNullOrEmpty() })
        }
    }

    @Test
    fun `a capitals game draws its options by capital`() {
        repeat(50) {
            val game = newGame(makeCapitalCountries(6), mode = "capitals")
            nextCountry(game)
            val capitals = game.choices.map { it.capital }
            assertEquals(capitals.size, capitals.toSet().size)
        }
    }

    @Test
    fun `wrong answer is remembered with what was picked`() {
        val game = newGame(makeCountries(20))
        nextCountry(game)
        val asked = game.current!!
        val wrong = game.choices.first { it != asked }
        answer(game, wrong)
        assertEquals(listOf(Mistake(asked, wrong, "flags")), game.mistakes)
    }

    @Test
    fun `right answers are not mistakes`() {
        val game = newGame(makeCountries(20))
        assertTrue(game.mistakes.isEmpty())
        nextCountry(game)
        answerRightOnce(game)
        assertTrue(game.mistakes.isEmpty())
    }

    @Test
    fun `mistakes keep their order`() {
        val game = newGame(makeCountries(20), unlimitedLives = true)
        val asked = mutableListOf<Country>()
        repeat(3) {
            nextCountry(game)
            asked.add(game.current!!)
            answerWrongOnce(game)
        }
        assertEquals(asked, game.mistakes.map { it.asked })
    }

    @Test
    fun `practice asks each question in its own mode`() {
        val countries = makeCapitalCountries(6)
        val questions = listOf("capitals" to countries[0], "flags" to countries[1], "match" to countries[2])
        val game = newMixedGame(questions, countries)
        assertNull(game.lives)
        val asked = mutableMapOf<String, String>()
        while (game.remaining.isNotEmpty()) {
            nextCountry(game)
            asked[game.current!!.code] = game.mode
            val texts = game.choices.map { game.answerField.of(it) }
            assertEquals(texts.size, texts.toSet().size)
            answerWrongOnce(game)
        }
        assertEquals(mapOf("C0" to "capitals", "C1" to "flags", "C2" to "match"), asked)
        assertEquals(setOf("capitals", "flags", "match"), game.mistakes.map { it.mode }.toSet())
    }

    @Test
    fun `the same seed draws the same order and options`() {
        val countries = makeCapitalCountries(20)
        val questions = countries.take(5).map { "flags" to it }

        fun play(seed: String): List<List<String>> {
            val game = newMixedGame(questions, countries, seed)
            val drawn = mutableListOf<List<String>>()
            while (game.remaining.isNotEmpty()) {
                nextCountry(game)
                drawn.add(game.choices.map { it.code })
                answerWrongOnce(game)
            }
            return drawn
        }

        assertEquals(play("2026-11-29"), play("2026-11-29"))
        assertNotEquals(play("2026-11-29"), play("2026-11-30"))
    }
}
