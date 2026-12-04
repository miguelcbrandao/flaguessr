package com.flaguessr.ui.guess

import androidx.datastore.preferences.core.PreferenceDataStoreFactory
import com.flaguessr.core.Daily
import com.flaguessr.core.DailyCountry
import com.flaguessr.core.GUESS
import com.flaguessr.core.MISTAKES_PREFIX
import com.flaguessr.core.MODES
import com.flaguessr.core.PROGRESS_PREFIX
import com.flaguessr.data.CodeStore
import com.flaguessr.data.GuessStore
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
import kotlin.random.Random
import kotlin.test.AfterTest
import kotlin.test.BeforeTest
import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertFalse
import kotlin.test.assertNotEquals
import kotlin.test.assertTrue

@OptIn(ExperimentalCoroutinesApi::class)
class GuessViewModelTest {
    private val folder: File = Files.createTempDirectory("guess").toFile()
    private val storeScope = CoroutineScope(UnconfinedTestDispatcher())
    private val main = StandardTestDispatcher()
    private val prefs = PreferenceDataStoreFactory.create(scope = storeScope) { File(folder, "test.preferences_pb") }
    private val store = GuessStore(prefs)
    private val progress = CodeStore(prefs, PROGRESS_PREFIX, MODES + GUESS)
    private val mistakes = CodeStore(prefs, MISTAKES_PREFIX)
    private val reviews = ReviewStore(prefs)

    private val countries = (0 until 16).associate { i ->
        val code = "C$i"
        code to DailyCountry(code, mapOf("en" to "Country $i"), emptyMap(), "Europe", emptySet(), emptySet(), i.toDouble(), 0.0)
    }
    private val answers = listOf("C0", "C1", "C2")

    @BeforeTest
    fun setUp() = Dispatchers.setMain(main)

    @AfterTest
    fun cleanUp() {
        Dispatchers.resetMain()
        storeScope.cancel()
        folder.deleteRecursively()
    }

    private fun TestScope.newViewModel(): GuessViewModel {
        val vm = GuessViewModel(store, progress, reviews, countries, answers, Random(7))
        vm.open()
        advanceUntilIdle()
        return vm
    }

    private fun GuessViewModel.wrong(): List<String> = countries.keys.filter { it != answer && it !in guesses }

    private fun TestScope.solve(vm: GuessViewModel, tries: Int) {
        repeat(tries - 1) {
            vm.guess(vm.wrong().first())
            advanceUntilIdle()
        }
        vm.guess(vm.answer)
        advanceUntilIdle()
    }

    private fun TestScope.lose(vm: GuessViewModel) {
        repeat(Daily.MAX_TRIES) {
            vm.guess(vm.wrong().first())
            advanceUntilIdle()
        }
        assertTrue(vm.finished)
    }

    @Test
    fun `the first open saves a shuffled list and asks its last country`() = runTest(main) {
        val vm = newViewModel()
        val deck = store.state.value.deck
        assertEquals(answers.toSet(), deck.toSet())
        assertEquals(deck.last(), vm.answer)
    }

    @Test
    fun `leaving in the middle keeps the country and its tries`() = runTest(main) {
        val vm = newViewModel()
        val first = vm.wrong().first()
        vm.guess(first)
        advanceUntilIdle()
        val again = GuessViewModel(store, progress, reviews, countries, answers, Random(99)).apply { open() }
        assertEquals(vm.answer, again.answer)
        assertEquals(listOf(first), again.guesses)
    }

    @Test
    fun `a finished country leaves the list, won or lost, and a new list comes when it runs out`() = runTest(main) {
        val vm = newViewModel()
        val played = mutableListOf<String>()
        for (round in 0 until 3) {
            played += vm.answer
            if (round == 1) lose(vm) else solve(vm, 2)
            assertTrue(vm.showEnd)
            assertEquals(2 - round, store.state.value.deck.size)
            assertEquals(emptyList(), store.state.value.guesses)
            vm.open()
            advanceUntilIdle()
        }
        assertEquals(answers.toSet(), played.toSet())
        assertEquals(3, store.state.value.deck.size)
        assertNotEquals(played.last(), vm.answer)
    }

    @Test
    fun `a solve counts for progress, a miss doesn't, and neither touches the mistakes`() = runTest(main) {
        val vm = newViewModel()
        val solved = vm.answer
        solve(vm, 1)
        vm.open()
        advanceUntilIdle()
        val missed = vm.answer
        lose(vm)
        assertEquals(setOf(solved), progress.known(GUESS))
        assertFalse(missed in progress.known(GUESS))
        assertEquals(0, mistakes.count())
    }

    @Test
    fun `a miss ends the streak and the best one stays, also after a restart`() = runTest(main) {
        val vm = newViewModel()
        solve(vm, 3)
        vm.open()
        advanceUntilIdle()
        solve(vm, 12)
        assertEquals(2, store.state.value.streak.streak)
        vm.open()
        advanceUntilIdle()
        lose(vm)
        assertEquals(0, store.state.value.streak.streak)
        assertEquals(2, store.state.value.streak.best)
        val reloaded = GuessStore(prefs).apply { load() }
        assertEquals(store.state.value, reloaded.state.value)
    }

    @Test
    fun `opening while a country is ending waits for its end screen`() = runTest(main) {
        val vm = newViewModel()
        val answer = vm.answer
        vm.guess(answer)
        vm.open()
        advanceUntilIdle()
        assertEquals(answer, vm.answer)
        assertTrue(vm.showEnd)
    }

    @Test
    fun `delete records clears the streaks, not the list or the country in play`() = runTest(main) {
        val vm = newViewModel()
        solve(vm, 1)
        vm.open()
        advanceUntilIdle()
        vm.guess(vm.wrong().first())
        advanceUntilIdle()
        val before = store.state.value
        store.clear()
        assertEquals(0, store.state.value.streak.best)
        assertEquals(before.deck, store.state.value.deck)
        assertEquals(before.guesses, store.state.value.guesses)
    }
}
