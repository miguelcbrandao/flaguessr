package com.flaguessr.core

import java.io.File

/** The repository's assets folder: core/ is two levels below it. */
val ASSETS_DIR = File("../app/src/main/assets")

val testAssets = AssetReader { path -> File(ASSETS_DIR, path).takeIf { it.exists() }?.readText() }

fun makeCountries(n: Int) = (0 until n).map { Country(name = "Country $it", code = "C$it") }

fun makeCapitalCountries(n: Int) =
    (0 until n).map { Country(name = "Country $it", code = "C$it", capital = "City $it") } +
        Country(name = "Twin", code = "TW", capital = "City 0")
