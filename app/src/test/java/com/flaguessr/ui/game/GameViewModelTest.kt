package com.flaguessr.ui.game

import androidx.datastore.preferences.core.PreferenceDataStoreFactory
import com.flaguessr.core.Country
import com.flaguessr.core.GameSettings
import com.flaguessr.core.MISTAKES_PREFIX
import com.flaguessr.core.PRACTICE_SETTINGS
import com.flaguessr.core.PROGRESS_PREFIX
import com.flaguessr.core.isWon
import com.flaguessr.data.CodeStore
import com.flaguessr.data.PreferenceStore
import com.flaguessr.data.RecordStore
import com.flaguessr.data.ReviewStore
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.cancel
import kotlinx.coroutines.test.StandardTestDispatcher
import kotlinx.coroutines.test.TestScope
import kotlinx.coroutines.test.UnconfinedTestDispatcher
import kotlinx.coroutines.test.advanceUntilIdle
import kotlinx.coroutines.test.resetMain
import kotlinx.coroutines.test.runTest
import kotlinx.coroutines.test.setMain
import java.io.File
import java.nio.file.Files
import java.time.LocalDate
import kotlin.test.AfterTest
import kotlin.test.BeforeTest
import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertFalse
import kotlin.test.assertNull
import kotlin.test.assertTrue

@OptIn(ExperimentalCoroutinesApi::class)
class GameViewModelTest {
    private val folder: File = Files.createTempDirectory("game").toFile()
    private val storeScope = CoroutineScope(UnconfinedTestDispatcher())
    private val main = StandardTestDispatcher()

    private val countries = (1..8).map { Country("Country $it", "C$it", "Capital $it", tier = 1, region = "Europe") }
    private val pools = mapOf("flags" to countries, "capitals" to countries, "match" to countries)
    private val classic = GameSettings("flags", setOf(1), null, false)
    private val rush = GameSettings("flags", setOf(1), null, true, rush = 30)

    private val prefs = PreferenceDataStoreFactory.create(scope = storeScope) { File(folder, "test.preferences_pb") }
    private val records = RecordStore(prefs)
    private val progress = CodeStore(prefs, PROGRESS_PREFIX)
    private val mistakes = CodeStore(prefs, MISTAKES_PREFIX)
    private val reviews = ReviewStore(prefs)
    private var today: LocalDate = LocalDate.of(2027, 1, 1)

    @BeforeTest
    fun setUp() = Dispatchers.setMain(main)

    @AfterTest
    fun cleanUp() {
        Dispatchers.resetMain()
        storeScope.cancel()
        folder.deleteRecursively()
    }

    private fun TestScope.newViewModel() = GameViewModel(
        records, progress, mistakes, reviews, PreferenceStore(prefs),
        now = { testScheduler.currentTime * 1_000_000 },
        today = { today },
    )

    private fun GameViewModel.answerRight() = choose(question!!.choices.indexOfFirst { it.code == question!!.country.code })
    private fun GameViewModel.answerWrong() = choose(question!!.choices.indexOfFirst { it.code != question!!.country.code })

    @Test
    fun `a classic game ends after the last flag and keeps its record`() = runTest(main) {
        val vm = newViewModel()
        assertTrue(vm.start(classic, pools))
        repeat(countries.size) {
            assertEquals(Stage.PLAYING, vm.stage)
            vm.answerRight()
            advanceUntilIdle()
        }
        assertEquals(Stage.END, vm.stage)
        assertEquals(80, vm.score)
        assertTrue(vm.newRecord)
        assertEquals(80, records.best(classic))
        assertEquals(countries.map { it.code }.toSet(), progress.known("flags"))
    }

    @Test
    fun `a second tap during the feedback is ignored`() = runTest(main) {
        val vm = newViewModel()
        vm.start(classic, pools)
        vm.answerWrong()
        vm.answerRight()
        advanceUntilIdle()
        assertEquals(listOf(false), vm.game!!.results)
        assertEquals(setOf(vm.game!!.mistakes.single().asked.code), mistakes.known("flags"))
    }

    @Test
    fun `leaving in the middle counts the score once`() = runTest(main) {
        val vm = newViewModel()
        vm.start(classic, pools)
        vm.answerRight()
        advanceUntilIdle()
        vm.exit()
        vm.exit()
        advanceUntilIdle()
        assertEquals(10, records.best(classic))
    }

    @Test
    fun `a rush mistake costs 3 seconds and no points`() = runTest(main) {
        val vm = newViewModel()
        vm.start(rush, pools)
        vm.answerWrong()
        assertEquals(27.0, vm.clock!!.left)
        assertEquals(0, vm.score)
        assertTrue(vm.penaltyShown)
    }

    @Test
    fun `a rush ends when the clock runs out and keeps the record`() = runTest(main) {
        val vm = newViewModel()
        vm.start(rush, pools)
        vm.answerRight()
        advanceUntilIdle()
        assertEquals(Stage.RUSH_END, vm.stage)
        assertEquals(0.0, vm.clock!!.left)
        assertEquals(10, records.best(rush))
        assertTrue(vm.newRecord)
    }

    @Test
    fun `the clock stops while the leave question is open`() = runTest(main) {
        val vm = newViewModel()
        vm.start(rush, pools)
        vm.askLeave()
        testScheduler.advanceTimeBy(10_000)
        assertEquals(30.0, vm.clock!!.left)
        vm.stay()
        testScheduler.advanceTimeBy(1_050)
        assertTrue(vm.clock!!.left < 30.0)
    }

    @Test
    fun `hiding the app stops a rush clock and asks, a classic game or a finished rush doesn't`() = runTest(main) {
        val vm = newViewModel()
        vm.start(classic, pools)
        vm.appHidden()
        assertFalse(vm.leaveAsked)
        vm.start(rush, pools)
        vm.appHidden()
        assertTrue(vm.leaveAsked)
        testScheduler.advanceTimeBy(10_000)
        assertEquals(30.0, vm.clock!!.left)
        vm.stay()
        advanceUntilIdle()
        assertEquals(Stage.RUSH_END, vm.stage)
        vm.appHidden()
        assertFalse(vm.leaveAsked)
    }

    /** A classic game over all 8 flags, the first `wrongs` answered wrong: 80 - 15 * wrongs points. */
    private fun TestScope.playClassic(vm: GameViewModel, wrongs: Int, settings: GameSettings = classic) {
        vm.start(settings, pools)
        repeat(countries.size) { i ->
            if (i < wrongs) vm.answerWrong() else vm.answerRight()
            advanceUntilIdle()
        }
        assertEquals(Stage.END, vm.stage)
    }

    @Test
    fun `Play is asked when a win beats the record, from the fifth finished game on`() = runTest(main) {
        val vm = newViewModel()
        var calls = 0
        vm.requestReview = { calls++; true }
        repeat(3) { playClassic(vm, wrongs = 2) }
        playClassic(vm, wrongs = 1)  // beats the record, but only 4 games
        assertEquals(0, calls)
        playClassic(vm, wrongs = 0)  // beats it again, 5th game
        assertEquals(1, calls)
        assertEquals(1, reviews.asks)
        assertEquals(5, reviews.gamesFinished)
    }

    @Test
    fun `an ask that doesn't reach Play isn't counted`() = runTest(main) {
        val vm = newViewModel()
        var calls = 0
        vm.requestReview = { calls++; false }
        repeat(4) { playClassic(vm, wrongs = 1) }
        playClassic(vm, wrongs = 0)
        assertEquals(1, calls)
        assertEquals(0, reviews.asks)
        assertNull(reviews.lastAsk)
        vm.requestReview = { calls++; true }
        val other = GameSettings("flags", setOf(1), 10, false)
        records.submit(other, 10)
        playClassic(vm, wrongs = 0, settings = other)
        assertEquals(2, calls)
        assertEquals(1, reviews.asks)
    }

    @Test
    fun `after an ask Play waits 15 days, and stops after 3 asks`() = runTest(main) {
        repeat(5) { reviews.finishGame() }
        val vm = newViewModel()
        var calls = 0
        vm.requestReview = { calls++; true }
        val setups = listOf(10, 20, 50, null).map { GameSettings("flags", setOf(1), it, false) } +
            GameSettings("flags", setOf(1), 10, true)
        setups.forEach { records.submit(it, 10) }
        val start = today
        for ((days, settings) in listOf(0L, 14L, 15L, 30L, 45L).zip(setups)) {
            today = start.plusDays(days)
            playClassic(vm, wrongs = 0, settings = settings)
        }
        assertEquals(3, calls)
        assertEquals(start.plusDays(30), reviews.lastAsk)
    }

    @Test
    fun `a first record, a tie or a lost game with more points doesn't ask`() = runTest(main) {
        repeat(5) { reviews.finishGame() }
        val vm = newViewModel()
        var calls = 0
        vm.requestReview = { calls++; true }
        playClassic(vm, wrongs = 0)  // first record
        playClassic(vm, wrongs = 0)  // tie
        assertEquals(0, calls)
        val threeLives = GameSettings("flags", setOf(1), 10, false)
        records.submit(threeLives, 20)
        vm.start(threeLives, pools)
        repeat(countries.size) { i ->
            if (i < 5) vm.answerRight() else vm.answerWrong()
            advanceUntilIdle()
        }
        assertEquals(Stage.END, vm.stage)
        assertFalse(isWon(vm.game!!))
        assertEquals(35, vm.score)
        assertEquals(0, calls)
        playClassic(vm, wrongs = 0, settings = threeLives)  // the same setup, won and beaten
        assertEquals(1, calls)
    }

    /** A rush with `rights` right answers; the clock then runs out. */
    private fun TestScope.playRush(vm: GameViewModel, rights: Int) {
        vm.start(rush, pools)
        repeat(rights) {
            vm.answerRight()
            testScheduler.advanceTimeBy(2_000)
        }
        advanceUntilIdle()
        assertEquals(Stage.RUSH_END, vm.stage)
        assertEquals(rights * 10, vm.score)
    }

    @Test
    fun `a rush asks only when it beats an earlier record`() = runTest(main) {
        repeat(5) { reviews.finishGame() }
        val vm = newViewModel()
        var calls = 0
        vm.requestReview = { calls++; true }
        playRush(vm, rights = 1)  // first record
        playRush(vm, rights = 1)  // tie
        assertEquals(0, calls)
        playRush(vm, rights = 2)
        assertEquals(1, calls)
    }

    @Test
    fun `practice asks only when it leaves no mistakes`() = runTest(main) {
        repeat(5) { reviews.finishGame() }
        val vm = newViewModel()
        var calls = 0
        vm.requestReview = { calls++; true }
        mistakes.add("flags", "C1")
        mistakes.add("flags", "C2")
        vm.start(PRACTICE_SETTINGS, pools)
        vm.answerRight()
        advanceUntilIdle()
        vm.answerWrong()
        advanceUntilIdle()
        assertEquals(Stage.END, vm.stage)
        assertEquals(1, mistakes.count())
        assertEquals(0, calls)
        vm.start(PRACTICE_SETTINGS, pools)
        vm.answerRight()
        advanceUntilIdle()
        assertEquals(0, mistakes.count())
        assertEquals(1, calls)
    }

    @Test
    fun `practice needs mistakes and clears the ones answered right`() = runTest(main) {
        val vm = newViewModel()
        assertFalse(vm.start(PRACTICE_SETTINGS, pools))
        mistakes.add("capitals", "C3")
        assertTrue(vm.start(PRACTICE_SETTINGS, pools))
        assertEquals("capitals", vm.question!!.mode)
        vm.answerRight()
        advanceUntilIdle()
        assertEquals(Stage.END, vm.stage)
        assertEquals(emptySet(), mistakes.known("capitals"))
        assertNull(records.best(PRACTICE_SETTINGS))
    }
}
