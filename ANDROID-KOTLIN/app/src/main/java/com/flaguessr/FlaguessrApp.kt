package com.flaguessr

import android.app.Application
import com.flaguessr.data.AppData

class FlaguessrApp : Application() {
    val data by lazy { AppData(this) }
}
