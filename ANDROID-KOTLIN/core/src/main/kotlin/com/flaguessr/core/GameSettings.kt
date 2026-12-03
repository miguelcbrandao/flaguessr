package com.flaguessr.core

const val PRACTICE = "practice"
const val DAILY = "daily"
val FLAG_COUNT_OPTIONS = listOf(10, 20, 50, null)
val TIER_NAMES = mapOf(1 to "easy", 2 to "medium", 3 to "hard")
const val DEFAULT_COUNT = 10

/** The choices that define one game, picked on a setup screen. */
data class GameSettings(
    val mode: String,
    val tiers: Set<Int>,
    val flagCount: Int?,
    val unlimitedLives: Boolean,
    val region: String? = null,
    val rush: Int? = null,  // Time Rush seconds; null = Classic
) {
    /** Where this setup's high score is stored (see Records.kt). */
    val recordKey: String
        get() = if (rush != null && rush != 0) rushRecordKey(mode, tiers, region, rush)
        else com.flaguessr.core.recordKey(mode, tiers, flagCount, unlimitedLives, region)

    /** What was chosen, for the screens: "Europe · Easy + Medium". */
    fun label(i18n: I18n): String = "${regionLabel(i18n, region)} · ${tiersLabel(i18n, tiers)}"
}

fun tierLabel(i18n: I18n, tier: Int): String = i18n.t("difficulty.${TIER_NAMES.getValue(tier)}")

/** The ticked difficulties on screen: "Easy + Medium". */
fun tiersLabel(i18n: I18n, tiers: Collection<Int>): String =
    tiers.sorted().joinToString(" + ") { tierLabel(i18n, it) }

/** A continent's name on screen (null = the whole world). */
fun regionLabel(i18n: I18n, region: String?): String =
    if (region == null) i18n.t("region.world") else i18n.t("region.$region")

val PRACTICE_SETTINGS = GameSettings(PRACTICE, emptySet(), null, true)
