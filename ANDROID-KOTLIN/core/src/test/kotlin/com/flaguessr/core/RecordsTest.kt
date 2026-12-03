package com.flaguessr.core

import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertFalse
import kotlin.test.assertNull
import kotlin.test.assertTrue

class RecordsTest {
    private val regions = listOf(null, "Africa", "Americas", "Asia", "Europe", "Oceania")
    private val tierMixes = listOf(setOf(1), setOf(2), setOf(3), setOf(1, 2), setOf(1, 3), setOf(2, 3), setOf(1, 2, 3))

    @Test
    fun `first positive score is a record`() {
        assertTrue(isNewRecord(10, null))
    }

    @Test
    fun `zero is never a record`() {
        assertFalse(isNewRecord(0, null))
        assertFalse(isNewRecord(0, 50))
    }

    @Test
    fun `must beat the record not tie it`() {
        assertFalse(isNewRecord(50, 50))
        assertTrue(isNewRecord(55, 50))
        assertFalse(isNewRecord(45, 50))
    }

    @Test
    fun `every setup gets its own key`() {
        val keys = buildSet {
            for (mode in listOf("flags", "capitals")) for (tiers in tierMixes) for (region in regions)
                for (count in listOf(10, 25, 50, 100, null)) for (unlimited in listOf(false, true))
                    add(recordKey(mode, tiers, count, unlimited, region))
        }
        assertEquals(2 * 7 * 6 * 5 * 2, keys.size)
        assertTrue(keys.all { it.startsWith(RECORD_PREFIX) })
    }

    @Test
    fun `old level records keep their keys`() {
        assertEquals("best.flags.1.25.lives", recordKey("flags", setOf(1), 25, false))
        assertEquals("best.flags.2.25.lives", recordKey("flags", setOf(1, 2), 25, false))
        assertEquals("best.capitals.3.all.nolives", recordKey("capitals", setOf(3), null, true))
    }

    @Test
    fun `old continent records keep their keys`() {
        assertEquals("best.flags.europe.25.lives", recordKey("flags", setOf(1, 2, 3), 25, false, "Europe"))
    }

    @Test
    fun `new mixes get new keys`() {
        assertEquals("best.flags.t2.25.lives", recordKey("flags", setOf(2), 25, false))
        assertEquals("best.flags.t13.10.lives", recordKey("flags", setOf(1, 3), 10, false))
        assertEquals("best.flags.asia.t12.10.lives", recordKey("flags", setOf(1, 2), 10, false, "Asia"))
    }

    @Test
    fun `tick order does not matter`() {
        assertEquals(recordKey("flags", setOf(1, 3), 10, false), recordKey("flags", listOf(3, 1), 10, false))
    }

    @Test
    fun `best of mode looks only at that mode`() {
        val records = mapOf(
            recordKey("flags", setOf(1), 10, false) to 80,
            recordKey("flags", setOf(1, 2), 50, true, "Europe") to 300,
            recordKey("match", setOf(1), 10, false) to 900,
        )
        assertEquals(300, bestOfMode(records, "flags"))
        assertNull(bestOfMode(records, "capitals"))
    }

    @Test
    fun `time rush keys are apart from classic and per duration`() {
        val rush30 = rushRecordKey("flags", setOf(1, 2), null, 30)
        val rush60 = rushRecordKey("flags", setOf(1, 2), null, 60)
        assertEquals("best.flags.2.rush60", rush60)
        assertTrue(rush30 != rush60)
        val classic = buildSet {
            for (count in listOf(10, 20, 50, null)) for (lives in listOf(false, true))
                add(recordKey("flags", setOf(1, 2), count, lives))
        }
        assertFalse(rush60 in classic)
        assertEquals("best.flags.europe.rush90", rushRecordKey("flags", setOf(1, 2, 3), "Europe", 90))
    }

    @Test
    fun `settings pick the rush key only in time rush`() {
        assertEquals("best.flags.2.10.lives", GameSettings("flags", setOf(1, 2), 10, false).recordKey)
        assertEquals("best.flags.2.rush60", GameSettings("flags", setOf(1, 2), 10, false, rush = 60).recordKey)
    }
}
