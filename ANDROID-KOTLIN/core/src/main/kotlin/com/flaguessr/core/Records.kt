package com.flaguessr.core

const val RECORD_PREFIX = "best."

private val OLD_LEVEL_KEYS = mapOf(setOf(1) to "1", setOf(1, 2) to "2", setOf(3) to "3")
private val ALL_TIERS = setOf(1, 2, 3)

/** The key part for a mix of tiers: "t13" for Easy + Hard. */
fun tiersPart(tiers: Collection<Int>): String = "t" + tiers.sorted().joinToString("")

/** Old keys are kept: an old level's mix without a continent, or a continent with every tier. */
fun recordKey(
    mode: String, tiers: Collection<Int>, flagCount: Int?, unlimitedLives: Boolean,
    region: String? = null,
): String {
    val count = flagCount?.toString() ?: "all"
    val lives = if (unlimitedLives) "nolives" else "lives"
    return "$RECORD_PREFIX$mode.${groupPart(tiers, region)}.$count.$lives"
}

/** Time Rush, apart from Classic and per duration: "best.flags.2.rush60". */
fun rushRecordKey(mode: String, tiers: Collection<Int>, region: String?, duration: Int): String =
    "$RECORD_PREFIX$mode.${groupPart(tiers, region)}.rush$duration"

fun groupPart(tiers: Collection<Int>, region: String?): String {
    val set = tiers.toSet()
    if (region == null) return OLD_LEVEL_KEYS[set] ?: tiersPart(set)
    if (set == ALL_TIERS) return region.lowercase()
    return "${region.lowercase()}.${tiersPart(set)}"
}

/** The highest record among every setup of `mode`. */
fun bestOfMode(records: Map<String, Int>, mode: String): Int? {
    val prefix = "$RECORD_PREFIX$mode."
    return records.filterKeys { it.startsWith(prefix) }.values.maxOrNull()
}

/** A score of 0 never sets a record. */
fun isNewRecord(score: Int, best: Int?): Boolean = score > 0 && (best == null || score > best)
