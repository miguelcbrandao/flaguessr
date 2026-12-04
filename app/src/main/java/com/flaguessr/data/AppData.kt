package com.flaguessr.data

import android.content.Context
import androidx.datastore.preferences.preferencesDataStore
import com.flaguessr.core.Country
import com.flaguessr.core.GUESS
import com.flaguessr.core.I18n
import com.flaguessr.core.MODES
import com.flaguessr.core.MISTAKES_PREFIX
import com.flaguessr.core.PROGRESS_PREFIX
import com.flaguessr.core.loadCountries
import com.flaguessr.core.loadDailyCountries
import com.flaguessr.core.guessAnswers
import com.flaguessr.core.loadSchedule
import com.flaguessr.core.withCapitals
import kotlinx.coroutines.async
import kotlinx.coroutines.awaitAll
import kotlinx.coroutines.coroutineScope

private val Context.dataStore by preferencesDataStore(name = "flaguessr")

/** Everything the screens read: the asset data and the stores, made once per app start. */
class AppData(context: Context) {
    val assets = AndroidAssetReader(context.assets)
    val i18n = I18n(assets)

    private val prefs = context.applicationContext.dataStore
    val records = RecordStore(prefs)
    val progress = CodeStore(prefs, PROGRESS_PREFIX, MODES + GUESS)
    val mistakes = CodeStore(prefs, MISTAKES_PREFIX)
    val daily = DailyStore(prefs)
    val guess = GuessStore(prefs)
    val reviews = ReviewStore(prefs)
    val preferences = PreferenceStore(prefs)

    val dailyCountries by lazy { loadDailyCountries(assets) }
    val schedule by lazy { loadSchedule(assets) }
    val guessAnswers by lazy { guessAnswers(schedule) }

    /** Each mode's countries in `language`: Capitals leaves out the places without a capital,
     *  Country Guess has only its answers. */
    fun pools(language: String): Map<String, List<Country>> {
        val countries = loadCountries(assets, i18n, language)
        val answers = guessAnswers.toSet()
        return mapOf(
            "flags" to countries, "capitals" to withCapitals(countries), "match" to countries,
            GUESS to countries.filter { it.code in answers },
        )
    }

    private var loaded = false

    /** Reads every store once; later calls (a recreated screen) do nothing. */
    suspend fun load() {
        if (loaded) return
        coroutineScope {
            listOf(
                async { records.load() }, async { progress.load() }, async { mistakes.load() },
                async { daily.load() }, async { guess.load() }, async { reviews.load() }, async { preferences.load() },
            ).awaitAll()
        }
        loaded = true
    }
}
