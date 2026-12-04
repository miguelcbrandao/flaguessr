package com.flaguessr.ui

import android.app.Activity
import com.google.android.play.core.review.ReviewManagerFactory
import com.google.android.play.core.ktx.launchReview
import com.google.android.play.core.ktx.requestReview
import kotlinx.coroutines.CancellationException

/** Asks Play for its review dialog. True if the request reached Play: Play alone decides
 *  whether the dialog shows, and never says if the player rated. False outside a Play install. */
suspend fun requestPlayReview(activity: Activity): Boolean = try {
    val manager = ReviewManagerFactory.create(activity)
    manager.launchReview(activity, manager.requestReview())
    true
} catch (e: CancellationException) {
    throw e
} catch (_: Exception) {
    false
}
