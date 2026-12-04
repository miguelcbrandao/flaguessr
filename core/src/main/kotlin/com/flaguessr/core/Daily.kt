package com.flaguessr.core

import kotlinx.serialization.json.double
import kotlinx.serialization.json.jsonArray
import kotlinx.serialization.json.jsonObject
import kotlinx.serialization.json.jsonPrimitive
import java.text.Normalizer
import java.time.Duration
import java.time.LocalDate
import java.time.LocalDateTime
import java.time.temporal.ChronoUnit
import java.util.Locale
import kotlin.math.PI
import kotlin.math.abs
import kotlin.math.asin
import kotlin.math.atan2
import kotlin.math.cos
import kotlin.math.ln
import kotlin.math.round
import kotlin.math.sin
import kotlin.math.sqrt
import kotlin.math.tan
import kotlin.math.withSign

/** The daily challenge: guess today's country in up to 12 tries, helped by hints.
 *  Pure rules; the data comes from assets/daily_countries.json and daily_schedule.json. */
object Daily {
    val LAUNCH: LocalDate = LocalDate.of(2026, 12, 2)  // day #1; changing it changes every day's country
    const val MAX_TRIES = 12
    val POINTS = listOf(1200, 1100, 1000, 750, 600, 500, 400, 300, 200, 150, 100, 50)
    const val MAX_SUGGESTIONS = 6
    const val EARTH_RADIUS_KM = 6371.0
    val DIRECTIONS = listOf("north", "north_east", "east", "south_east", "south", "south_west", "west", "north_west")
    val SHARE_ARROWS = listOf(
        "⬆️", "↗️", "➡️", "↘️",
        "⬇️", "↙️", "⬅️", "↖️",
    )
    const val FAILED = MAX_TRIES  // the last slot of the distribution: not solved
}

data class DailyCountry(
    val code: String,
    val names: Map<String, String>,
    val aliases: Map<String, List<String>>,
    val continent: String,
    val borders: Set<String>,
    val languages: Set<String>,
    val lat: Double,
    val lon: Double,
) {
    fun name(language: String): String = names[language]?.ifEmpty { null } ?: names.getValue("en")
}

fun loadDailyCountries(assets: AssetReader): Map<String, DailyCountry> {
    val data = assets.json("daily_countries.json")!!.jsonObject
    return data.getValue("countries").jsonArray.associate { element ->
        val c = element.jsonObject
        fun strings(key: String) = c.getValue(key).jsonArray.map { it.jsonPrimitive.content }
        val code = c.getValue("code").jsonPrimitive.content
        code to DailyCountry(
            code = code,
            names = c.getValue("names").jsonObject.mapValues { it.value.jsonPrimitive.content },
            aliases = c.getValue("aliases").jsonObject.mapValues { (_, list) ->
                list.jsonArray.map { it.jsonPrimitive.content }
            },
            continent = c.getValue("continent").jsonPrimitive.content,
            borders = strings("borders").toSet(),
            languages = strings("languages").toSet(),
            lat = c.getValue("lat").jsonPrimitive.double,
            lon = c.getValue("lon").jsonPrimitive.double,
        )
    }
}

fun loadSchedule(assets: AssetReader): List<String> =
    assets.json("daily_schedule.json")!!.jsonObject.getValue("days").jsonArray.map { it.jsonPrimitive.content }

/** 0 on the launch day. A phone set before the launch plays day 0. */
fun dayIndex(today: LocalDate): Int = maxOf(0, ChronoUnit.DAYS.between(Daily.LAUNCH, today).toInt())

fun answerOf(day: Int, schedule: List<String>): String = schedule[day % schedule.size]  // wraps around if it ever runs out

/** Until the next local midnight, when a new country comes. */
fun timeToNext(now: LocalDateTime): Duration = Duration.between(now, now.toLocalDate().plusDays(1).atStartOfDay())

/** Points for solving on try `tries` (1-12); null = not solved. */
fun points(tries: Int?): Int = if (tries != null && tries > 0) Daily.POINTS[tries - 1] else 0

// ---------- Search ----------

private class Plain(val text: String, val starts: List<Int>, val ends: List<Int>)

private fun isCombining(codePoint: Int): Boolean = when (Character.getType(codePoint).toByte()) {
    Character.NON_SPACING_MARK, Character.ENCLOSING_MARK, Character.COMBINING_SPACING_MARK -> true
    else -> false
}

/** Lowercase, no accents, punctuation as spaces; and where in `text` each letter came from. */
private fun plainWithPositions(text: String): Plain {
    val plain = StringBuilder()
    val starts = mutableListOf<Int>()
    val ends = mutableListOf<Int>()
    var i = 0
    while (i < text.length) {
        val codePoint = text.codePointAt(i)
        val end = i + Character.charCount(codePoint)
        val decomposed = Normalizer.normalize(text.substring(i, end), Normalizer.Form.NFKD)
        decomposed.codePoints().forEach { part ->
            if (isCombining(part)) return@forEach
            val piece = if (Character.isLetterOrDigit(part)) {
                String(Character.toChars(part)).lowercase(Locale.ROOT)
            } else " "
            if (piece == " " && (plain.isEmpty() || plain.last() == ' ')) return@forEach
            for (ch in piece) {
                plain.append(ch)
                starts.add(i)
                ends.add(end)
            }
        }
        i = end
    }
    if (plain.isNotEmpty() && plain.last() == ' ') {
        plain.setLength(plain.length - 1)
        starts.removeAt(starts.lastIndex)
        ends.removeAt(ends.lastIndex)
    }
    return Plain(plain.toString(), starts, ends)
}

fun plain(text: String): String = plainWithPositions(text).text

/** 0 = the text starts with the query, 1 = another word does, null = no match. */
private fun match(query: String, text: String): Int? {
    val p = plain(text)
    return when {
        p.startsWith(query) -> 0
        " $query" in p -> 1
        else -> null
    }
}

/** Up to MAX_SUGGESTIONS countries not guessed yet, starts-with matches first. */
fun search(query: String, countries: Collection<DailyCountry>, language: String, guessed: Set<String>): List<DailyCountry> {
    val q = plain(query)
    if (q.isEmpty()) return emptyList()
    val found = mutableListOf<Triple<Int, String, DailyCountry>>()
    for (country in countries) {
        if (country.code in guessed) continue
        val texts = listOf(country.name(language)) + country.aliases[language].orEmpty()
        val rank = texts.mapNotNull { match(q, it) }.minOrNull() ?: continue
        found.add(Triple(rank, plain(country.name(language)), country))
    }
    return found.sortedWith(compareBy({ it.first }, { it.second }))
        .take(Daily.MAX_SUGGESTIONS).map { it.third }
}

/** The name split around the typed part (before, bold, after); no bold if it isn't there. */
fun highlight(name: String, query: String): Triple<String, String, String> {
    val q = plain(query)
    val p = plainWithPositions(name)
    if (q.isEmpty()) return Triple("", "", name)
    val start = when {
        p.text.startsWith(q) -> 0
        " $q" in p.text -> p.text.indexOf(" $q") + 1
        else -> return Triple("", "", name)
    }
    val first = p.starts[start]
    val last = p.ends[start + q.length - 1]
    return Triple(name.substring(0, first), name.substring(first, last), name.substring(last))
}

// ---------- Hints ----------

data class Hints(
    val correct: Boolean,
    val sameContinent: Boolean,
    val borders: Boolean,
    val sharesLanguage: Boolean,
    val km: Int,  // rounded to tens
    val direction: Int,  // index in DIRECTIONS, from the guess towards the answer
)

private fun Double.radians() = this * PI / 180

/** Haversine distance between the capitals. */
fun distanceKm(a: DailyCountry, b: DailyCountry): Double {
    val lat1 = a.lat.radians()
    val lat2 = b.lat.radians()
    val h = sin((lat2 - lat1) / 2).let { it * it } +
        cos(lat1) * cos(lat2) * sin((b.lon.radians() - a.lon.radians()) / 2).let { it * it }
    return 2 * Daily.EARTH_RADIUS_KM * asin(sqrt(h))
}

/** Constant-heading (rhumb line) bearing in degrees: what a flat map shows. */
fun bearing(a: DailyCountry, b: DailyCountry): Double {
    val lat1 = a.lat.radians()
    val lat2 = b.lat.radians()
    var dLon = b.lon.radians() - a.lon.radians()
    if (abs(dLon) > PI) dLon -= (2 * PI).withSign(dLon)  // the short way round, across the date line
    val dPsi = ln(tan(PI / 4 + lat2 / 2) / tan(PI / 4 + lat1 / 2))
    return (atan2(dLon, dPsi) * 180 / PI).mod(360.0)
}

fun direction(degrees: Double): Int = round(degrees / 45).toInt() % 8

fun hints(guess: DailyCountry, answer: DailyCountry): Hints {
    if (guess.code == answer.code) return Hints(true, true, true, true, 0, 0)
    return Hints(
        correct = false,
        sameContinent = guess.continent == answer.continent,
        borders = answer.code in guess.borders || guess.code in answer.borders,
        sharesLanguage = guess.languages.any { it in answer.languages },
        km = (round(distanceKm(guess, answer) / 10) * 10).toInt(),
        direction = direction(bearing(guess, answer)),
    )
}

fun formatKm(km: Int, thousands: String): String = String.format(Locale.US, "%,d km", km).replace(",", thousands)

// ---------- One day's game ----------

/** The saved tries go on the same day; a new date starts a new game. */
fun todaysGuesses(savedDay: Int?, saved: List<String>, today: Int): List<String> =
    if (savedDay == today) saved.toList() else emptyList()

/** The try (1-12) that found the answer, or null. */
fun solvedOn(guesses: List<String>, answer: String): Int? = guesses.indexOf(answer).takeIf { it >= 0 }?.plus(1)

fun isFinished(guesses: List<String>, answer: String): Boolean = answer in guesses || guesses.size >= Daily.MAX_TRIES

/** Never says the country: only the squares and arrows of each try. */
fun shareText(day: Int, guesses: List<String>, answer: String, countries: Map<String, DailyCountry>): String {
    val tries = solvedOn(guesses, answer)
    val lines = mutableListOf("Flaguessr #${day + 1} · ${tries ?: "X"}/${Daily.MAX_TRIES}")
    for (code in guesses) {
        val h = hints(countries.getValue(code), countries.getValue(answer))
        if (h.correct) {
            lines.add("🟩🟩🟩🎯")
            continue
        }
        val squares = listOf(h.sameContinent, h.borders, h.sharesLanguage)
            .joinToString("") { if (it) "🟩" else "🟥" }
        lines.add(squares + Daily.SHARE_ARROWS[h.direction])
    }
    return lines.joinToString("\n")
}

// ---------- Stats over the days ----------

data class Stats(
    val streak: Int = 0,  // days in a row solved
    val bestStreak: Int = 0,
    val played: Int = 0,
    val lastPlayed: Int? = null,  // day index
    val lastSolved: Int? = null,
    val solves: List<Int> = List(Daily.MAX_TRIES + 1) { 0 },  // tries 1-12, failed
)

/** Counts a finished day once; a failed day breaks the streak. */
fun addResult(stats: Stats, day: Int, tries: Int?): Stats {
    if (stats.lastPlayed == day) return stats
    val solved = tries != null && tries > 0
    val solves = stats.solves.toMutableList()
    solves[if (solved) tries - 1 else Daily.FAILED] += 1
    val streak = when {
        !solved -> 0
        stats.lastSolved == day - 1 -> stats.streak + 1
        else -> 1
    }
    return Stats(
        streak = streak,
        bestStreak = maxOf(stats.bestStreak, streak),
        played = stats.played + 1,
        lastPlayed = day,
        lastSolved = if (solved) day else stats.lastSolved,
        solves = solves,
    )
}

/** A day gone by without a solve already shows 0. */
fun shownStreak(stats: Stats, today: Int): Int =
    if (stats.lastSolved == today || stats.lastSolved == today - 1) stats.streak else 0

fun solvesTotal(stats: Stats): Int = stats.solves.take(Daily.FAILED).sum()
