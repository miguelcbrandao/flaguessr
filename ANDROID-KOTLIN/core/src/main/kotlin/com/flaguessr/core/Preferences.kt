package com.flaguessr.core

/** App-wide settings (Settings screen), not GameSettings. */
object Preferences {
    val LAYOUTS = listOf("list", "grid")
    const val DEFAULT_SFX_VOLUME = 0.25
    val FEEDBACK_SPEEDS = linkedMapOf("Fast" to 0.5, "Normal" to 1.0, "Slow" to 2.0)
    const val DEFAULT_FEEDBACK = "Fast"
}
