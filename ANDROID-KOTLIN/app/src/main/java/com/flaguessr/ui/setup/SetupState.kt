package com.flaguessr.ui.setup

import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.lifecycle.ViewModel
import com.flaguessr.core.CHOICES_COUNT
import com.flaguessr.core.Country
import com.flaguessr.core.DEFAULT_COUNT
import com.flaguessr.core.DEFAULT_TIERS
import com.flaguessr.core.GameSettings
import com.flaguessr.core.MODES
import com.flaguessr.core.Rush
import com.flaguessr.core.gamePool

/** One mode's setup choices, kept while the app is open. */
class SetupState(val mode: String) {
    var tiers by mutableStateOf(DEFAULT_TIERS)
        private set
    var region by mutableStateOf<String?>(null)
        private set
    var unlimitedLives by mutableStateOf(false)
    var count by mutableStateOf<Int?>(DEFAULT_COUNT)
        private set
    var rush by mutableStateOf(false)
    var duration by mutableIntStateOf(Rush.DEFAULT_DURATION)

    fun settings(): GameSettings =
        if (rush) GameSettings(mode, tiers, null, true, region, rush = duration)
        else GameSettings(mode, tiers, count, unlimitedLives, region)

    fun poolSize(countries: List<Country>, region: String? = this.region): Int =
        gamePool(countries, tiers, region).size

    /** False if nothing changed: the last ticked difficulty stays. */
    fun toggleTier(tier: Int, countries: List<Country>): Boolean {
        if (tier in tiers) {
            if (tiers.size == 1) return false
            tiers = tiers - tier
        } else {
            tiers = tiers + tier
        }
        if (poolSize(countries) < CHOICES_COUNT) region = null
        fitCount(countries)
        return true
    }

    fun pickRegion(region: String?, countries: List<Country>) {
        this.region = region
        fitCount(countries)
    }

    fun pickCount(count: Int?) {
        this.count = count
    }

    /** A count as big as the pool becomes "All". */
    fun fitCount(countries: List<Country>) {
        val count = count
        if (count != null && count >= poolSize(countries)) this.count = null
    }
}

class SetupViewModel : ViewModel() {
    val states = MODES.associateWith { SetupState(it) }
}
