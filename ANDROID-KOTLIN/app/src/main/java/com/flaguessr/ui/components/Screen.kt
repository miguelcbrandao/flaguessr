package com.flaguessr.ui.components

import androidx.compose.foundation.Image
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawingPadding
import androidx.compose.foundation.layout.width
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.unit.dp
import com.flaguessr.ui.theme.Dimens
import com.flaguessr.ui.theme.Theme
import com.flaguessr.ui.theme.assetImage

/** The theme's background behind everything, drawn under the status and navigation bars. */
@Composable
fun Background(content: @Composable () -> Unit) {
    Box(Modifier.fillMaxSize()) {
        Image(assetImage(Theme.palette.background), null, Modifier.fillMaxSize(), contentScale = ContentScale.Crop)
        content()
    }
}

/** A page: the background, and with `title` a top bar with the back button. */
@Composable
fun Screen(
    title: String? = null,
    onBack: (() -> Unit)? = null,
    topBar: (@Composable () -> Unit)? = null,
    content: @Composable ColumnScope.() -> Unit,
) {
    Background {
        Column(Modifier.fillMaxSize().safeDrawingPadding(), horizontalAlignment = Alignment.CenterHorizontally) {
            when {
                topBar != null -> topBar()
                title != null -> TitleBar(title, onBack)
            }
            content()
        }
    }
}

@Composable
private fun TitleBar(title: String, onBack: (() -> Unit)?) {
    val modern = Theme.isModern
    Row(Modifier.fillMaxWidth().height(56.dp).padding(start = if (modern) 12.dp else 4.dp),
        verticalAlignment = Alignment.CenterVertically) {
        if (onBack != null) {
            TopIconButton(Icons.AutoMirrored.Filled.ArrowBack, onBack)
            Spacer(Modifier.width(if (modern) 12.dp else 0.dp))
        }
        InkText(title, Dimens.HEADER_SIZE, bold = modern)
    }
}
