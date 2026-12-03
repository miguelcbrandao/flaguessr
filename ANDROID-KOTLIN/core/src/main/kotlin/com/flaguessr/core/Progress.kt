package com.flaguessr.core

const val PROGRESS_PREFIX = "progress."
const val MISTAKES_PREFIX = "mistakes."

/** The known country codes as one text, "BR,FR,JP", the way they are stored. */
fun encode(codes: Set<String>): String = codes.sorted().joinToString(",")

/** The opposite of encode(). Nothing stored yet means nothing known. */
fun decode(text: String?): Set<String> = if (text.isNullOrEmpty()) emptySet() else text.split(",").toSet()

/** (known, total) for the world (key null) and each continent. */
fun regionProgress(countries: List<Country>, known: Set<String>): Map<String?, Pair<Int, Int>> {
    val groups = linkedMapOf<String?, List<Country>>(null to countries)
    for (region in REGION_NAMES) groups[region] = countries.filter { it.region == region }
    return groups.mapValues { (_, group) -> group.count { it.code in known } to group.size }
}
