package com.flaguessr

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.core.os.ConfigurationCompat
import com.flaguessr.core.deviceLanguage
import com.flaguessr.ui.Gallery

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        val data = (application as FlaguessrApp).data
        val locales = ConfigurationCompat.getLocales(resources.configuration)
        data.i18n.setLanguage(deviceLanguage((0 until locales.size()).map { locales[it]!!.language }))
        setContent { Gallery(data.i18n) }
    }
}
