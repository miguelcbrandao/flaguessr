package com.flaguessr.ui.game

import androidx.datastore.preferences.core.PreferenceDataStoreFactory
import com.flaguessr.core.Country
import com.flaguessr.core.GameSettings
import com.flaguessr.core.MISTAKES_PREFIX
import com.flaguessr.core.PRACTICE_SETTINGS
import com.flaguessr.core.PROGRESS_PREFIX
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
    private fun TestScope.playClassic(vm: GameViewModel, wrongs: Int) {
        vm.start(classic, pools)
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
