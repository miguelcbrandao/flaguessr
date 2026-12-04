package com.flaguessr.ui.daily

import androidx.datastore.preferences.core.PreferenceDataStoreFactory
import com.flaguessr.core.Daily
import com.flaguessr.core.DailyCountry
import com.flaguessr.data.DailyStore
import com.flaguessr.data.ReviewStore
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.cancel
import kotlinx.coroutines.test.StandardTestDispatcher
import kotlinx.coroutines.test.TestScope
import kotlinx.coroutines.test.UnconfinedTestDispatcher
import kotlinx.coroutines.test.advanceTimeBy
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
import kotlin.test.assertTrue

@OptIn(ExperimentalCoroutinesApi::class)
class DailyViewModelTest {
    private val folder: File = Files.createTempDirectory("daily").toFile()
    private val storeScope = CoroutineScope(UnconfinedTestDispatcher())
    private val main = StandardTestDispatcher()
    private val prefs = PreferenceDataStoreFactory.create(scope = storeScope) { File(folder, "test.preferences_pb") }
    private val store = DailyStore(prefs)
    private val reviews = ReviewStore(prefs)

    private val countries = (0 until 14).associate { i ->
        val code = "C$i"
        code to DailyCountry(code, mapOf("en" to "Country $i"), emptyMap(), "Europe", emptySet(), emptySet(), i.toDouble(), 0.0)
    }
    private val schedule = listOf("C0", "C1")
    private var today: LocalDate = Daily.LAUNCH

    @BeforeTest
    fun setUp() = Dispatchers.setMain(main)

    @AfterTest
    fun cleanUp() {
        Dispatchers.resetMain()
        storeScope.cancel()
        folder.deleteRecursively()
    }

    private fun newViewModel() = DailyViewModel(store, reviews, countries, schedule) { today }.apply { open() }

    @Test
    fun `solving shows the end a second later and counts the day`() = runTest(main) {
        val vm = newViewModel()
        vm.guess("C5")
        advanceUntilIdle()
        assertFalse(vm.showEnd)
        vm.guess("C0")
        advanceTimeBy(500)
        assertFalse(vm.showEnd)
        advanceUntilIdle()
        assertTrue(vm.showEnd)
        assertEquals(listOf("C5", "C0"), store.guessesFor(0))
        assertEquals(1, store.state.value.stats.solves[1])
        assertEquals(1, store.state.value.stats.streak)
    }

    @Test
    fun `a second tap before the save, a repeat or a guess after the end is ignored`() = runTest(main) {
        val vm = newViewModel()
        vm.guess("C5")
        vm.guess("C6")
        advanceUntilIdle()
        vm.guess("C5")
        assertEquals(listOf("C5"), vm.guesses)
        vm.guess("C0")
        advanceUntilIdle()
        vm.guess("C7")
        assertEquals(listOf("C5", "C0"), vm.guesses)
    }

    @Test
    fun `twelve misses end the day as failed`() = runTest(main) {
        val vm = newViewModel()
        for (i in 2 until 14) {
            vm.guess("C$i")
            advanceUntilIdle()
        }
        assertTrue(vm.finished)
        assertTrue(vm.showEnd)
        assertEquals(1, store.state.value.stats.solves[Daily.FAILED])
        assertEquals(0, store.state.value.stats.streak)
    }

    @Test
    fun `reopening keeps today's game and a finished one can't be replayed`() = runTest(main) {
        val vm = newViewModel()
        vm.guess("C5")
        advanceUntilIdle()
        val again = newViewModel()
        assertEquals(listOf("C5"), again.guesses)
        assertFalse(again.showEnd)
        again.guess("C0")
        advanceUntilIdle()
        val later = newViewModel()
        assertTrue(later.showEnd)
        assertEquals(1, store.state.value.stats.played)
    }

    @Test
    fun `past midnight a finished game becomes the new day's, one in progress stays`() = runTest(main) {
        val vm = newViewModel()
        vm.guess("C5")
        advanceUntilIdle()
        today = today.plusDays(1)
        vm.checkNewDay()
        assertEquals(0, vm.day)
        vm.guess("C0")
        advanceUntilIdle()
        vm.checkNewDay()
        assertEquals(1, vm.day)
        assertEquals("C1", vm.answer)
        assertEquals(emptyList(), vm.guesses)
        assertFalse(vm.showEnd)
    }

    /** Solves today's country on try `tries`, then moves to the next day. */
    private fun TestScope.solve(tries: Int, onAsk: suspend () -> Boolean) {
        val vm = newViewModel()
        vm.requestReview = onAsk
        val wrong = countries.keys.filter { it != vm.answer }
        repeat(tries - 1) {
            vm.guess(wrong[it])
            advanceUntilIdle()
        }
        vm.guess(vm.answer)
        advanceUntilIdle()
        today = today.plusDays(1)
    }

    /** Misses today's country 12 times, then moves to the next day. */
    private fun TestScope.lose(onAsk: suspend () -> Boolean) {
        val vm = newViewModel()
        vm.requestReview = onAsk
        countries.keys.filter { it != vm.answer }.take(Daily.MAX_TRIES).forEach {
            vm.guess(it)
            advanceUntilIdle()
        }
        assertTrue(vm.finished)
        today = today.plusDays(1)
    }

    @Test
    fun `the second solved day is the first that may ask`() = runTest(main) {
        repeat(4) { reviews.finishGame() }
        var calls = 0
        val ask: suspend () -> Boolean = { calls++; true }
        solve(1, ask)
        assertEquals(0, calls)
        solve(3, ask)
        assertEquals(1, calls)
    }

    @Test
    fun `a lost day doesn't ask`() = runTest(main) {
        repeat(4) { reviews.finishGame() }
        var calls = 0
        val ask: suspend () -> Boolean = { calls++; true }
        solve(1, ask)
        solve(4, ask)
        lose(ask)
        assertEquals(0, calls)
        solve(3, ask)
        assertEquals(1, calls)
    }

    @Test
    fun `Play is asked once, for a quick solve from the second solved day on`() = runTest(main) {
        repeat(4) { reviews.finishGame() }
        var calls = 0
        val ask: suspend () -> Boolean = { calls++; true }
        solve(1, ask)  // the first solved day
        assertEquals(0, calls)
        solve(4, ask)  // too many tries
        assertEquals(0, calls)
        solve(3, ask)
        assertEquals(1, calls)
        assertTrue(store.state.value.reviewAsked)
        assertEquals(1, reviews.asks)
        today = today.plusDays(30)
        solve(1, ask)  // asked before: this moment never comes back
        assertEquals(1, calls)
    }

    @Test
    fun `a daily ask that doesn't reach Play leaves the moment open`() = runTest(main) {
        repeat(4) { reviews.finishGame() }
        var calls = 0
        solve(1) { calls++; false }
        solve(2) { calls++; false }
        assertEquals(1, calls)
        assertFalse(store.state.value.reviewAsked)
        assertEquals(0, reviews.asks)
        solve(3) { calls++; true }
        assertEquals(2, calls)
        assertTrue(store.state.value.reviewAsked)
        assertEquals(1, reviews.asks)
    }
}
