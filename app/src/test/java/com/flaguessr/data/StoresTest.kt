package com.flaguessr.data

import androidx.datastore.core.DataStore
import androidx.datastore.preferences.core.PreferenceDataStoreFactory
import androidx.datastore.preferences.core.Preferences
import com.flaguessr.core.GameSettings
import com.flaguessr.core.PROGRESS_PREFIX
import com.flaguessr.core.Preferences as Prefs
import com.flaguessr.core.Daily
import com.flaguessr.core.Stats
import com.flaguessr.core.addResult
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.cancel
import kotlinx.coroutines.test.UnconfinedTestDispatcher
import kotlinx.coroutines.test.runTest
import java.io.File
import java.nio.file.Files
import java.time.LocalDate
import kotlin.test.AfterTest
import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertFalse
import kotlin.test.assertNull
import kotlin.test.assertTrue

/** The stores against a real DataStore file in a temp folder; "reopen" reads it back like a new app start. */
@OptIn(ExperimentalCoroutinesApi::class)
class StoresTest {
    private val folder: File = Files.createTempDirectory("stores").toFile()
    private val scopes = mutableListOf<CoroutineScope>()

    private fun open(): DataStore<Preferences> {
        // One DataStore per file at a time: the previous one is closed first.
        scopes.forEach { it.cancel() }
        val scope = CoroutineScope(UnconfinedTestDispatcher())
        scopes.add(scope)
        val file = File(folder, "test.preferences_pb")
        return PreferenceDataStoreFactory.create(scope = scope) { file }
    }

    @AfterTest
    fun cleanUp() {
        scopes.forEach { it.cancel() }
        folder.deleteRecursively()
    }

    private val europe = GameSettings("flags", setOf(1, 2), 10, false, "Europe")

    @Test
    fun `records keep only scores that beat the old one and survive a restart`() = runTest {
        val store = RecordStore(open()).apply { load() }
        assertTrue(store.submit(europe, 50))
        assertFalse(store.submit(europe, 50))  // a tie isn't a record
        assertFalse(store.submit(europe, 0))
        val again = RecordStore(open()).apply { load() }
        assertEquals(50, again.best(europe))
        assertEquals(50, again.bestOfMode("flags"))
        assertNull(again.bestOfMode("capitals"))
    }

    @Test
    fun `clearing records leaves the other data`() = runTest {
        val prefs = open()
        val records = RecordStore(prefs).apply { load() }
        val progress = CodeStore(prefs, PROGRESS_PREFIX).apply { load() }
        records.submit(europe, 50)
        progress.add("flags", "BR")
        records.clear()
        assertNull(records.best(europe))
        val reopened = open()
        assertTrue(RecordStore(reopened).apply { load() }.records.value.isEmpty())
        assertEquals(setOf("BR"), CodeStore(reopened, PROGRESS_PREFIX).apply { load() }.known("flags"))
    }

    @Test
    fun `codes are kept per mode and come back after a restart`() = runTest {
        val store = CodeStore(open(), "mistakes.").apply { load() }
        store.add("flags", "BR")
        store.add("flags", "FR")
        store.add("capitals", "BR")
        store.remove("flags", "FR")
        store.remove("match", "JP")  // never added: nothing happens
        assertEquals(2, store.count())
        val again = CodeStore(open(), "mistakes.").apply { load() }
        assertEquals(setOf("BR"), again.known("flags"))
        assertEquals(setOf("BR"), again.known("capitals"))
        assertEquals(emptySet(), again.known("match"))
        again.clear()
        assertEquals(0, CodeStore(open(), "mistakes.").apply { load() }.count())
    }

    @Test
    fun `preferences start at the defaults`() = runTest {
        val values = PreferenceStore(open()).apply { load() }.values.value
        assertFalse(values.colorblind)
        assertEquals(0.25, values.sfxVolume)
        assertEquals(Prefs.DEFAULT_FEEDBACK, values.feedbackSpeed)
        assertEquals(0.5, values.feedbackSeconds)
        assertNull(values.language)
        assertEquals("list", values.layout)
    }

    @Test
    fun `preferences come back after a restart and the volume stays between 0 and 1`() = runTest {
        val store = PreferenceStore(open()).apply { load() }
        store.setLanguage("pt")
        store.setTheme("modern_dark")
        store.setLayout("grid")
        store.setFeedbackSpeed("Slow")
        store.setColorblind(true)
        store.setSfxVolume(1.7)
        val values = PreferenceStore(open()).apply { load() }.values.value
        assertEquals("pt", values.language)
        assertEquals("modern_dark", values.theme)
        assertEquals("grid", values.layout)
        assertEquals(2.0, values.feedbackSeconds)
        assertTrue(values.colorblind)
        assertEquals(1.0, values.sfxVolume)
    }

    @Test
    fun `today's tries come back on the same day only`() = runTest {
        val store = DailyStore(open()).apply { load() }
        store.saveGuesses(5, listOf("BR", "CO"))
        val again = DailyStore(open()).apply { load() }
        assertEquals(listOf("BR", "CO"), again.guessesFor(5))
        assertEquals(emptyList(), again.guessesFor(6))
    }

    @Test
    fun `daily stats survive a restart and delete records keeps today's game`() = runTest {
        val store = DailyStore(open()).apply { load() }
        store.saveGuesses(11, listOf("PE"))
        store.finish(10, 3)
        store.finish(11, 1)
        store.markReviewAsked()
        val again = DailyStore(open()).apply { load() }
        assertEquals(addResult(addResult(Stats(), 10, 3), 11, 1), again.state.value.stats)
        assertTrue(again.state.value.reviewAsked)
        again.clear()
        val cleared = DailyStore(open()).apply { load() }
        assertEquals(Stats(), cleared.state.value.stats)
        assertEquals(listOf("PE"), cleared.guessesFor(11))
    }

    @Test
    fun `stats with no solved day yet are stored and read back`() {
        val stats = addResult(Stats(), 4, null)
        assertEquals(stats, DailyStore.decodeStats(DailyStore.encodeStats(stats)))
        assertEquals(Stats(), DailyStore.decodeStats(DailyStore.encodeStats(Stats())))
    }

    @Test
    fun `stats saved with 10 tries keep their misses as misses`() {
        val old = """{"streak":1,"best_streak":2,"played":5,"last_played":4,"last_solved":4,"solves":[1,0,0,0,0,0,0,0,0,1,3]}"""
        val solves = DailyStore.decodeStats(old).solves
        assertEquals(Daily.MAX_TRIES + 1, solves.size)
        assertEquals(1, solves[9])
        assertEquals(0, solves[10])
        assertEquals(3, solves[Daily.FAILED])
    }

    @Test
    fun `review asks are counted and survive a restart`() = runTest {
        val today = LocalDate.of(2026, 12, 3)
        val store = ReviewStore(open()).apply { load() }
        repeat(5) { store.finishGame() }
        assertTrue(store.mayAsk(today))
        store.asked(today)
        val again = ReviewStore(open()).apply { load() }
        assertEquals(5, again.gamesFinished)
        assertEquals(1, again.asks)
        assertEquals(today, again.lastAsk)
        assertFalse(again.mayAsk(today.plusDays(14)))
    }
}
