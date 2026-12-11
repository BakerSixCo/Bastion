package com.bastion.terminal.ui

import android.Manifest
import android.app.Activity
import android.content.Context
import android.content.ContextWrapper
import android.content.Intent
import android.content.pm.PackageManager
import android.net.Uri
import android.provider.Settings
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.platform.LocalContext
import androidx.core.app.ActivityCompat
import androidx.lifecycle.compose.LifecycleResumeEffect
import com.bastion.terminal.nav.GpsReading
import com.bastion.terminal.nav.LocationSource

/** The rules for asking for location, as plain functions (LocationAskTest). */
internal object LocationPermission {
    /**
     * Android 12 and later ignore a request for precise location on its own: precise and approximate are asked for
     * together, and the user picks. BASTION reads the GPS provider only, so it needs precise.
     */
    val ASK = arrayOf(Manifest.permission.ACCESS_FINE_LOCATION, Manifest.permission.ACCESS_COARSE_LOCATION)

    /**
     * Turned down for good: BASTION has asked before, it is still not granted, and Android would not explain it again.
     * Android then shows no dialog at all, so the only way left is BASTION's page in Phone settings.
     */
    fun blocked(granted: Boolean, askedBefore: Boolean, wouldExplain: Boolean): Boolean = !granted && askedBefore && !wouldExplain

    /** Button text: what the tap will actually do. */
    fun action(blocked: Boolean): String = if (blocked) "Allow in Phone settings" else "Allow GPS"

    const val BLOCKED_HELP = "Location was turned down for BASTION. In Phone settings, open Permissions, then Location, " +
        "and allow it with precise location on."
}

/** [blocked]: a tap opens BASTION's page in Phone settings, because Android will not ask again. */
internal class LocationAsk(val blocked: Boolean, private val go: () -> Unit) {
    fun ask() = go()
}

internal tailrec fun Context.findActivity(): Activity? = when (this) {
    is Activity -> this
    is ContextWrapper -> baseContext.findActivity()
    else -> null
}

/**
 * Asks for location the way Android requires ([LocationPermission.ASK]); once the user has turned it down for good,
 * opens BASTION's app page in Phone settings instead of a request Android would silently drop (Android's guidance for
 * permanently denied permissions). Re-checked whenever BASTION comes back to the front.
 */
@Composable
internal fun rememberLocationAsk(onGranted: () -> Unit = {}): LocationAsk {
    val ctx = LocalContext.current
    val activity = remember(ctx) { ctx.findActivity() }
    val prefs = remember(ctx) { ctx.getSharedPreferences("device", Context.MODE_PRIVATE) }
    fun check(): Boolean = LocationPermission.blocked(
        granted = ctx.checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION) == PackageManager.PERMISSION_GRANTED,
        askedBefore = prefs.getBoolean(ASKED, false),
        wouldExplain = activity?.let { ActivityCompat.shouldShowRequestPermissionRationale(it, Manifest.permission.ACCESS_FINE_LOCATION) } ?: true,
    )
    var blocked by remember { mutableStateOf(check()) }
    val launcher = rememberLauncherForActivityResult(ActivityResultContracts.RequestMultiplePermissions()) { result ->
        prefs.edit().putBoolean(ASKED, true).apply()
        blocked = check()
        if (result[Manifest.permission.ACCESS_FINE_LOCATION] == true) onGranted()
    }
    LifecycleResumeEffect(Unit) {
        blocked = check()
        onPauseOrDispose { }
    }
    return LocationAsk(blocked) {
        if (check()) {
            blocked = true
            openSettingsPage(ctx, Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.fromParts("package", ctx.packageName, null)))
        } else {
            launcher.launch(LocationPermission.ASK)
        }
    }
}

private const val ASKED = "location_asked"

@Composable
internal fun rememberGpsReading(source: LocationSource): GpsReading {
    val reading by source.reading.collectAsState()
    LifecycleResumeEffect(source) {
        source.start()
        onPauseOrDispose { }
    }
    return reading
}

internal fun openLocationSettings(context: Context) {
    openSettingsPage(context, Intent(Settings.ACTION_LOCATION_SOURCE_SETTINGS))
}

/**
 * Opens one Android settings page inside BASTION's own task: kiosk mode keeps Settings off the lock-task list
 * (harden-1), and a locked task may start another app's activity only within itself. Back returns to BASTION.
 */
internal fun openSettingsPage(context: Context, intent: Intent) {
    runCatching {
        val activity = context.findActivity()
        if (activity != null) activity.startActivity(intent) else context.startActivity(intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
    }
}

@Composable
internal fun LocationSettingsButton() {
    val context = LocalContext.current
    OutlinedButton(onClick = { openLocationSettings(context) }) { Text("Turn on Location") }
}

@Composable
internal fun GpsNotice(status: GpsReading.Status) {
    status.notice?.let { Text(it, style = MaterialTheme.typography.bodyMedium) }
    if (status == GpsReading.Status.OFF) LocationSettingsButton()
    if (status == GpsReading.Status.WAITING) Text(GpsReading.FIRST_FIX, style = MaterialTheme.typography.bodySmall)
}
