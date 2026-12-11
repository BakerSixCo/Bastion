package com.bastion.terminal.nav

import android.Manifest
import android.annotation.SuppressLint
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.content.pm.PackageManager
import android.location.Location
import android.location.LocationListener
import android.location.LocationManager
import android.os.Looper
import android.os.SystemClock
import androidx.core.content.ContextCompat
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow

/**
 * This phone's position from GPS (owner decision 2026-11-22). Uses Android's
 * own LocationManager — satellites only, no Google location service and no
 * network lookup. The position stays in memory; it is used for distances and
 * bearings and is never written to disk or sent anywhere by this class.
 */
@SuppressLint("MissingPermission")   // every request is made only after hasPermission()
internal class LocationSource private constructor(private val app: Context) {

    private val lm = app.getSystemService(LocationManager::class.java)
    private val _reading = MutableStateFlow(GpsReading(isGpsEnabled(), hasPermission()))
    val reading: StateFlow<GpsReading> = _reading
    private var requested = false
    private var fast = false
    // Once Location is off, ignore cached or queued fixes from before it comes back on.
    private var minimumFixNanos = if (_reading.value.enabled) 0L else SystemClock.elapsedRealtimeNanos()

    private val listener = LocationListener { l -> publish(l) }

    private val gps = GpsSubscription(
        request = { fast ->
            val m = lm ?: error("no location service")
            m.requestLocationUpdates(LocationManager.GPS_PROVIDER, if (fast) 1_000L else 10_000L, if (fast) 0f else 10f, listener, Looper.getMainLooper())
        },
        remove = { lm?.removeUpdates(listener) },
    )

    init {
        // The application-context receiver follows the same process lifetime as this singleton.
        ContextCompat.registerReceiver(app, object : BroadcastReceiver() {
            override fun onReceive(context: Context, intent: Intent) = refresh()
        }, IntentFilter().apply {
            addAction(LocationManager.MODE_CHANGED_ACTION)
            addAction(LocationManager.PROVIDERS_CHANGED_ACTION)
        }, ContextCompat.RECEIVER_NOT_EXPORTED)
    }

    private fun hasPermission(): Boolean =
        app.checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION) == PackageManager.PERMISSION_GRANTED

    private fun isGpsEnabled(): Boolean = runCatching {
        lm != null && lm.isLocationEnabled && lm.isProviderEnabled(LocationManager.GPS_PROVIDER)
    }.getOrDefault(false)

    /** Check settings at the point of use, including while a settings broadcast is still queued. */
    fun readingNow(): GpsReading = _reading.value.withAvailability(isGpsEnabled(), hasPermission())

    private fun publish(l: Location) {
        val reading = _reading.value
        if (!reading.enabled || !reading.permitted || !isGpsEnabled() || !hasPermission()) return
        if (l.elapsedRealtimeNanos < minimumFixNanos) return
        val f = Nav.Fix(l.latitude, l.longitude, if (l.hasAccuracy()) l.accuracy else null, l.time, l.elapsedRealtimeNanos / 1_000_000L)
        _reading.value = reading.withFix(f)
    }

    /** Starts GPS updates when available. Safe to call repeatedly from the main thread. */
    fun start() {
        requested = true
        refresh()
    }

    private fun refresh() {
        val wasEnabled = _reading.value.enabled
        val now = readingNow()
        if (!now.enabled && wasEnabled) minimumFixNanos = SystemClock.elapsedRealtimeNanos()
        _reading.value = now
        if (!requested || !now.enabled || !now.permitted) {
            gps.stop()
            return
        }
        if (!gps.listening && minimumFixNanos == 0L && now.lastFix == null) {
            runCatching { lm?.getLastKnownLocation(LocationManager.GPS_PROVIDER)?.let(::publish) }
        }
        gps.start(fast)
    }

    /**
     * One fresh fix now, beside the regular updates. Those come only after 10 m of movement, so someone standing
     * still when a trail starts would otherwise get no start point (found on emulator 2026-12-08).
     */
    fun freshFix() {
        val now = readingNow()
        if (!now.enabled || !now.permitted) return
        val m = lm ?: return
        runCatching {
            if (android.os.Build.VERSION.SDK_INT >= 30) {
                m.getCurrentLocation(LocationManager.GPS_PROVIDER, null, app.mainExecutor) { l -> if (l != null) publish(l) }
            } else {
                @Suppress("DEPRECATION")
                m.requestSingleUpdate(LocationManager.GPS_PROVIDER, { l -> publish(l) }, Looper.getMainLooper())
            }
        }
    }

    /** Turn-by-turn needs a fix every second; otherwise every 10 s / 10 m saves battery. */
    fun fast(on: Boolean) {
        val wasFast = fast
        val wasListening = gps.listening
        fast = on
        start()
        if (wasListening && wasFast != on) gps.rate(on)
    }

    companion object {
        @Volatile private var inst: LocationSource? = null
        fun get(context: Context): LocationSource =
            inst ?: synchronized(this) { inst ?: LocationSource(context.applicationContext).also { inst = it } }
    }
}

/**
 * Whether GPS updates are registered, kept true only while a registration really holds (pure logic,
 * unit-tested). A rate switch removes the old request before making the new one; if the new one fails
 * (permission withdrawn, provider off) nothing is registered any more, so [listening] goes false and a
 * later [start] registers again instead of returning early.
 */
internal class GpsSubscription(private val request: (fast: Boolean) -> Unit, private val remove: () -> Unit) {
    var listening = false; private set

    fun start(fast: Boolean = false): Boolean {
        if (listening) return true
        listening = runCatching { request(fast) }.isSuccess
        return listening
    }

    fun rate(fast: Boolean) {
        if (!listening) return
        runCatching { remove(); request(fast) }.onFailure {
            listening = false
            runCatching { remove() }
        }
    }

    fun stop() {
        if (!listening) return
        runCatching { remove() }
        listening = false
    }
}
