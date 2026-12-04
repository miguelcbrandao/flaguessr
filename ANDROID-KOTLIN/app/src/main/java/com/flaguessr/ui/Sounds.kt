package com.flaguessr.ui

import android.content.Context
import android.media.AudioAttributes
import android.media.SoundPool

private val SOUNDS = mapOf(
    "confirmation" to "sounds/right_glass.wav",
    "click" to "sounds/click.wav",
    "error" to "sounds/wrong.wav",
    "select" to "sounds/select.wav",
    "bong" to "sounds/bong.wav",
    "win" to "sounds/win.mp3",
    "game_over" to "sounds/game_over.wav",
)

/** The sound effects, loaded once; they mix with the player's music instead of pausing it. */
class SoundPlayer(context: Context) {
    private val pool = SoundPool.Builder()
        .setMaxStreams(4)
        .setAudioAttributes(
            AudioAttributes.Builder()
                .setUsage(AudioAttributes.USAGE_GAME)
                .setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION)
                .build(),
        )
        .build()

    private val ids: Map<String, Int> = SOUNDS.mapValues { (_, path) ->
        context.assets.openFd(path).use { pool.load(it, 1) }
    }

    /** `volume` from 0.0 (off) to 1.0. */
    fun play(name: String, volume: Double) {
        if (volume <= 0) return
        val id = ids[name] ?: return
        pool.play(id, volume.toFloat(), volume.toFloat(), 1, 0, 1f)
    }

    fun release() = pool.release()
}
