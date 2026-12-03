package com.flaguessr.core

/** Shrinking long names to fit their buttons, by counting letters (no measuring). */
object TextFit {
    const val CHAR_WIDTH = 0.52  // a letter's width, in font sizes

    const val CONTENT_WIDTH = 332
    const val GAP = 12
    const val HALF_BUTTON_WIDTH = (CONTENT_WIDTH - GAP) / 2
    const val GRID_LABEL_WIDTH = HALF_BUTTON_WIDTH - 20
    const val LIST_LABEL_WIDTH = CONTENT_WIDTH - 68

    const val CHOICE_TEXT_SIZE = 22
    const val CHOICE_MIN_SIZE = 18
    const val GRID_CHOICE_SIZE = 18
    const val GRID_CHOICE_MIN_SIZE = 14
    const val CHOICE_MAX_LINES = 2
    const val LIST_CHOICE_LINES = 1
    const val FRAME_NAME_LINES = 3

    const val HEART_SIZE = 22
    const val HEART_SPACING = 1
    const val HEARTS_WIDTH = 7 * HEART_SIZE + 6 * HEART_SPACING
}

/** How many lines `text` takes, wrapped at spaces, `lineChars` letters per line. */
fun wrappedLines(text: String, lineChars: Int): Int {
    var lines = 0
    var used = 0
    for (word in text.split(Regex("\\s+")).filter { it.isNotEmpty() }) {
        if (lines > 0 && used + 1 + word.length <= lineChars) {
            used += 1 + word.length
            continue
        }
        val pieces = (word.length + lineChars - 1) / lineChars  // a word longer than a line breaks inside
        lines += pieces
        used = word.length - (pieces - 1) * lineChars
    }
    return lines
}

/** The largest font size, `size` down to `minimum`, that fits `text` in `lines` lines. */
fun fitSize(text: String, width: Int, lines: Int, size: Int, minimum: Int): Int {
    for (candidate in size downTo minimum + 1) {
        val lineChars = maxOf(1, (width / (TextFit.CHAR_WIDTH * candidate)).toInt())
        if (wrappedLines(text, lineChars) <= lines) return candidate
    }
    return minimum
}

/** Largest heart size (at most HEART_SIZE) that fits `lives` hearts in HEARTS_WIDTH. */
fun heartSize(lives: Int): Int {
    if (lives <= 0) return TextFit.HEART_SIZE
    val fitting = Math.floorDiv(TextFit.HEARTS_WIDTH - (lives - 1) * TextFit.HEART_SPACING, lives)
    return minOf(TextFit.HEART_SIZE, fitting)
}
