package com.bastion.terminal.map

import android.content.Context
import okhttp3.Interceptor
import okhttp3.OkHttpClient
import org.maplibre.android.MapLibre
import org.maplibre.android.module.http.HttpRequestUtil
import java.io.IOException

/**
 * The only file that may name MapLibre's HTTP classes (gap plan 2.5; NetworkGuardTest allows exactly this file).
 * MapLibre links OkHttp even when every source is local, so BASTION closes that door twice:
 * 1. `MapLibre.setConnected(false)`: MapLibre treats the phone as offline.
 * 2. Its HTTP client is replaced by one whose only interceptor refuses every request before it leaves the phone.
 * Styles come only from [MapStyle], which accepts local files only. The run-time proof (zero bytes on the network
 * while the map is used) is measured on the phone.
 */
object MapLibreHost {
    @Volatile private var ready = false

    /** Every request MapLibre tries; it should stay 0. Counted, never logged with its address. */
    @Volatile var refused: Int = 0
        private set

    @Synchronized
    fun init(context: Context) {
        if (ready) return
        MapLibre.getInstance(context.applicationContext)
        MapLibre.setConnected(false)
        HttpRequestUtil.setOkHttpClient(
            OkHttpClient.Builder()
                .addInterceptor(Interceptor { refused++; throw IOException("BASTION never connects to the internet") })
                .build(),
        )
        ready = true
    }
}
