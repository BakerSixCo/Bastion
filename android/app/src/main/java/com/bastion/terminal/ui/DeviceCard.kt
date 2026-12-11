package com.bastion.terminal.ui

import android.app.Activity
import android.content.Context
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Card
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import com.bastion.terminal.device.DeviceManager
import com.bastion.terminal.security.AppLock
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

/** Kiosk setting: lock the phone to BASTION and its companion apps. */
object Kiosk {
    private fun prefs(c: Context) = c.getSharedPreferences("device", Context.MODE_PRIVATE)
    fun isOn(c: Context): Boolean = prefs(c).getBoolean("kiosk", false)
    fun set(c: Context, on: Boolean) = prefs(c).edit().putBoolean("kiosk", on).apply()

    /** Applies the setting to this activity. Only does anything when BASTION is device manager. */
    fun sync(activity: Activity) {
        if (!DeviceManager.isOwner(activity)) return
        DeviceManager.refreshKiosk(activity)
        val on = isOn(activity)
        // Restrictions on their own: stopLockTask throws from any activity but the one that started lock task, and
        // before 12-11 that skipped clearing them, so USB debugging stayed blocked with kiosk off (emulator 12-11).
        runCatching { DeviceManager.applyKioskRestrictions(activity, enabled = on) }
            .onFailure { android.util.Log.w("BastionDevice", "Could not apply kiosk restrictions", it) }
        runCatching { if (on) activity.startLockTask() else DeviceManager.endLockTask(activity) }
            .onFailure { android.util.Log.w("BastionDevice", "Could not apply kiosk lock task", it) }
    }
}

/** Home card: what BASTION controls on this phone, in plain words. */
@Composable
fun DeviceCard(onKioskChanged: (Boolean) -> Unit) {
    val ctx = LocalContext.current
    var tick by remember { mutableIntStateOf(0) }
    val owner = remember(tick) { DeviceManager.isOwner(ctx) }
    var kiosk by remember(tick) { mutableStateOf(Kiosk.isOn(ctx)) }
    var lines by remember { mutableStateOf<List<String>>(emptyList()) }
    var confirmRelease by remember { mutableStateOf(false) }
    var working by remember { mutableStateOf<String?>(null) }
    val scope = rememberCoroutineScope()

    Card {
        Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
            StatusTitle("Device manager", owner, okWord = "on", notWord = "off")
            Text(
                if (owner) "BASTION manages this phone: it installs the companion apps from the kit folder, grants " +
                    "their permissions, and is the home screen."
                else "BASTION is an ordinary app on this phone. On a dedicated phone, the PC setup tool can make it " +
                    "the device manager (needs a factory-reset phone with no accounts), so it installs and sets up " +
                    "everything for you.",
                style = MaterialTheme.typography.bodyMedium,
            )
            if (owner) {
                Text(AppLock.wipeDescription(deviceOwner = true), style = MaterialTheme.typography.bodyMedium)
                // Both run off the main thread: copying the kit's apps (about 500 MB) on it froze the screen, so the
                // button showed no press and was tapped twice (S24+ 12-02).
                fun run(label: String, work: () -> List<String>, after: () -> Unit = {}) {
                    working = label
                    scope.launch {
                        lines = withContext(Dispatchers.IO) { work() }
                        working = null
                        after()
                    }
                }
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    OutlinedButton(onClick = { run("Applying setup…", { DeviceManager.apply(ctx) }) { tick++ } },
                        enabled = working == null) { Text("Apply setup") }
                    OutlinedButton(onClick = { run("Installing kit apps…", { DeviceManager.installKit(ctx) }) },
                        enabled = working == null) { Text("Install kit apps") }
                }
                working?.let { w ->
                    LinearProgressIndicator(Modifier.fillMaxWidth())
                    Text(w, style = MaterialTheme.typography.bodySmall)
                }
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Column(Modifier.weight(1f)) {
                        Text("Lock phone to BASTION", style = MaterialTheme.typography.titleSmall)
                        Text(
                            "Keeps BASTION, companion apps, Phone, Messages, the file picker and apps you add available. " +
                                // Release builds also block USB debugging (KioskPolicy); seen on the S24+ 12-11, unsaid.
                                if (com.bastion.terminal.BuildConfig.DEBUG) {
                                    "Blocks factory reset in Settings, safe boot, adding users and USB file transfer."
                                } else {
                                    "Blocks factory reset in Settings, safe boot, adding users, USB file transfer and USB " +
                                        "debugging. Turning this off allows them again; USB debugging must then be turned " +
                                        "back on in Developer options."
                                },
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                    }
                    Switch(checked = kiosk, onCheckedChange = {
                        kiosk = it
                        Kiosk.set(ctx, it)
                        ctx.findActivity()?.let(Kiosk::sync)
                        onKioskChanged(it)
                    })
                }
                var hide by remember(tick) { mutableStateOf(DeviceManager.hiddenApps(ctx).isNotEmpty()) }
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Column(Modifier.weight(1f)) {
                        Text("Hide other apps", style = MaterialTheme.typography.titleSmall)
                        Text(
                            "Hides the browser, Play Store, mail, video and every other app that isn't BASTION, one of " +
                                "its companions or an app you added. Phone, Messages and Contacts always stay. Hidden apps can't run or update. " +
                                "Switch off to bring them back.",
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                    }
                    Switch(checked = hide, onCheckedChange = {
                        hide = it
                        lines = listOf(if (it) DeviceManager.hideOtherApps(ctx) else DeviceManager.showHiddenApps(ctx))
                    })
                }
                TextButton(onClick = { confirmRelease = true }) { Text("Stop managing this phone") }
            }
            lines.forEach { Text(it, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant) }
        }
    }
    if (confirmRelease) AlertDialog(
        onDismissRequest = { confirmRelease = false },
        title = { Text("Stop managing this phone?") },
        text = { Text("BASTION gives up the device-manager role and stops being the home screen. Your data stays. Getting the role back needs the PC setup tool and a factory reset.") },
        confirmButton = {
            TextButton(onClick = {
                confirmRelease = false
                Kiosk.set(ctx, false)
                onKioskChanged(false)
                ctx.findActivity()?.let { runCatching { DeviceManager.endLockTask(it) } }
                lines = listOf(DeviceManager.release(ctx)); tick++
            }) { Text("Stop managing") }
        },
        dismissButton = { TextButton(onClick = { confirmRelease = false }) { Text("Cancel") } },
    )
}
