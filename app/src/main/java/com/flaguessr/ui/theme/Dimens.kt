package com.flaguessr.ui.theme

import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.flaguessr.core.TextFit

/** Sizes from ui/theme.py: text sizes in sp, lengths in dp (Flet's pixels are the same unit). */
object Dimens {
    val TITLE_SIZE = 64.sp
    val ANSWER_SIZE = 30.sp
    val RESULT_SIZE = 48.sp
    val CONGRATS_SIZE = 30.sp
    val FACE_SIZE = 110.dp
    val BEST_SIZE = 20.sp
    val TROPHY_SIZE = 18.dp
    val BUTTON_TEXT_SIZE = 24.sp
    val SUBTITLE_SIZE = 32.sp
    val LABEL_SIZE = 20.sp
    val SCORE_SIZE = 36.sp
    val PROGRESS_SIZE = 20.sp
    val BUTTON_ICON_SIZE = 34.dp
    val QUESTION_SIZE = 26.sp
    val FRAME_NAME_SIZE = 36.sp
    val HINT_SIZE = 16.sp
    val HEADER_SIZE = 30.sp
    val SECTION_SIZE = 20.sp
    const val SMALL_TEXT_SIZE = 16  // up to this size, texts use the "small" font

    val CONTENT_WIDTH = TextFit.CONTENT_WIDTH.dp
    val FRAME_PADDING = 14.dp
    val FRAME_HEIGHT = 232.dp
    val FLAG_WIDTH = CONTENT_WIDTH - FRAME_PADDING * 2
    val FLAG_HEIGHT = FRAME_HEIGHT - FRAME_PADDING * 2
    val GAP = TextFit.GAP.dp
    val SETUP_GAP = 14.dp
    val BUTTON_WIDTH = 240.dp
    val BUTTON_HEIGHT = 56.dp
    val HALF_BUTTON_WIDTH = TextFit.HALF_BUTTON_WIDTH.dp
    val THIRD_BUTTON_WIDTH = ((TextFit.CONTENT_WIDTH - 2 * TextFit.GAP) / 3).dp
    val LIST_CHOICE_HEIGHT = 60.dp
    val LIST_FLAG_CHOICE_HEIGHT = 76.dp
    val GRID_CHOICE_HEIGHT = 92.dp
    val QUESTION_HEIGHT = 70.dp
    val CHOICE_MARK_SIZE = 16.dp
    val CORNER_RADIUS = 14.dp
    const val CHIP_OPACITY = 0.6f
    val BIG_RADIUS = 22.dp
    val HINT_FLAG_WIDTH = 30.dp
    val HINT_FLAG_HEIGHT = 20.dp
    val HINT_GAP = 8.dp
    val HINT_TEXT_SIZE = 12.sp

    const val FADE_IN_MS = 400
    const val FLAG_SLIDE_MS = 300
    const val FLAG_OUT_MS = 150
    const val CHOICES_FADE_MS = 250
    const val PRESS_MS = 90
}
