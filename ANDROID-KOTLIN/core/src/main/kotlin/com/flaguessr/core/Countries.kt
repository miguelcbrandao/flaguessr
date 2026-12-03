package com.flaguessr.core

import kotlinx.serialization.json.int
import kotlinx.serialization.json.jsonArray
import kotlinx.serialization.json.jsonObject
import kotlinx.serialization.json.jsonPrimitive
import kotlinx.serialization.json.contentOrNull

val TIERS = listOf(1, 2, 3)
val DEFAULT_TIERS = setOf(1, 2)

val REGIONS = mapOf(
    "Africa" to "Africa",
    "Asia" to "Asia",
    "Europe" to "Europe",
    "North America" to "Americas",
    "Central America" to "Americas",
    "South America" to "Americas",
    "Oceania" to "Oceania",
    "Australia" to "Oceania",
)
val REGION_NAMES = listOf("Africa", "Americas", "Asia", "Europe", "Oceania")

val CAPITAL_FIXES = mapOf(
    "FM" to "Palikir",
    "PW" to "Ngerulmud",
    "KZ" to "Astana",
    "BI" to "Gitega",
    "GQ" to "Ciudad de la Paz",
    "LK" to "Sri Jayawardenepura Kotte",
)

data class Country(
    val name: String,
    val code: String,
    val capital: String? = null,
    val tier: Int = 3,
    val region: String? = null,
)

/** Names and capitals in `language`; codes, tiers and regions never change. */
fun loadCountries(assets: AssetReader, i18n: I18n, language: String = DEFAULT_LANGUAGE): List<Country> {
    val names = i18n.read(language, "countries")
    val capitals = i18n.read(language, "capitals")
    val data = assets.json("countries.json")!!.jsonArray
    val tiers = assets.json("difficulty.json")!!.jsonObject.mapValues { it.value.jsonPrimitive.int }
    return data.map { element ->
        val item = element.jsonObject
        val code = item["code"]!!.jsonPrimitive.content
        var capital = CAPITAL_FIXES[code]
            ?: item["capital_name"]?.jsonPrimitive?.contentOrNull?.ifEmpty { null }
        if (capital != null) capital = capitals[code] ?: capital
        val continent = item["continent"]?.jsonPrimitive?.contentOrNull
        Country(
            name = names[code] ?: item["name"]!!.jsonPrimitive.content,
            code = code,
            capital = capital,
            tier = tiers[code] ?: 3,
            region = REGIONS[continent],
        )
    }
}

/** The countries of the ticked difficulties (a set of tiers). */
fun forTiers(countries: List<Country>, tiers: Collection<Int>) = countries.filter { it.tier in tiers }

/** The countries of one continent (one of REGION_NAMES). */
fun forRegion(countries: List<Country>, region: String) = countries.filter { it.region == region }

/** The ticked tiers, and the continent if one was chosen (null = world). */
fun gamePool(countries: List<Country>, tiers: Collection<Int>, region: String?): List<Country> {
    val pool = forTiers(countries, tiers)
    return if (region == null) pool else forRegion(pool, region)
}

/** Only the countries that have a capital: the ones the Capitals mode can ask about. */
fun withCapitals(countries: List<Country>) = countries.filter { !it.capital.isNullOrEmpty() }
