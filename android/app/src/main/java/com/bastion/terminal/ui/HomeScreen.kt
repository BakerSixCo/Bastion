package com.bastion.terminal.ui

import android.Manifest
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.location.LocationManager
import android.os.BatteryManager
import android.os.SystemClock
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Search
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Card
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableLongStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.bastion.terminal.guide.Flow
import com.bastion.terminal.guide.FlowSession
import com.bastion.terminal.guide.FlowStore
import com.bastion.terminal.mesh.MeshInbox
import com.bastion.terminal.mesh.MeshMessage
import com.bastion.terminal.nav.LocationSource
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.withContext

/**
 * Home, field first (`nav-home-1`, owner 11-30; review `docs/home-review-2026-12-01.md`): the emergency guides, then
 * the apps, then where you are, what came in over the mesh, battery/GPS/radio, and a quick Ask box. Setup lives in
 * Settings behind the gear. Every state is honest ([HomeText]).
 */
@Composable
fun HomeScreen(
    modifier: Modifier = Modifier,
    onEmergency: () -> Unit = {},
    onOpenMap: () -> Unit = {},
    onOpenMesh: () -> Unit = {},
    onAsk: (String) -> Unit = {},
) {
    var message by remember { mutableStateOf<String?>(null) }
    val field = rememberFieldState()
    Column(
        modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(16.dp),
    ) {
        EmergencySection(onEmergency)
        StatusLine(field)
        AppsGrid(onMessage = { message = it })
        message?.let { Text(it, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant) }
        PositionCard(field, onOpenMap)
        MeshCard(onOpenMesh)
        QuickAsk(onAsk)
    }
}

/** The red EMERGENCY button, then one big button per approved guide (none ship yet: said plainly). */
@Composable
private fun EmergencySection(onEmergency: () -> Unit) {
    val ctx = LocalContext.current
    var guides by remember { mutableStateOf<List<Flow>?>(null) }
    LaunchedEffect(Unit) { guides = withContext(Dispatchers.IO) { FlowStore.load(ctx).flows.filter { it.entry && !it.test } } }
    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        EmergencyButton(onEmergency)
        val g = guides
        when {
            g == null -> Unit
            g.isEmpty() -> Text("No approved emergency guides yet.", style = MaterialTheme.typography.bodyMedium)
            else -> g.forEach { f ->
                Button(
                    onClick = { FlowSession.get(ctx).open(f); onEmergency() },
                    modifier = Modifier.fillMaxWidth().heightIn(min = 64.dp),
                    colors = ButtonDefaults.buttonColors(containerColor = EmergencyRed, contentColor = Color.White),
                ) { Text(f.title, fontSize = 20.sp, fontWeight = FontWeight.Bold) }
            }
        }
    }
}

/** Battery · GPS · radio, one line. "Unknown" where BASTION cannot tell. */
@Composable
private fun StatusLine(s: FieldState) {
    val ctx = LocalContext.current
    val battery = remember(s.now) { batteryOf(ctx) }
    Text(
        listOf(HomeText.battery(battery.first, battery.second), HomeText.gps(s.permission, s.gpsOn, s.position.current), HomeText.RADIO)
            .joinToString("  ·  "),
        style = MaterialTheme.typography.bodyMedium,
        color = MaterialTheme.colorScheme.onSurfaceVariant,
    )
}

@Composable
private fun PositionCard(s: FieldState, onOpenMap: () -> Unit) {
    Card(Modifier.fillMaxWidth()) {
        Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
            Text("Your position", style = MaterialTheme.typography.titleMedium, modifier = Modifier.semantics { heading() })
            Text(
                s.position.main,
                style = if (s.position.main.firstOrNull()?.isDigit() == true) MaterialTheme.typography.headlineSmall.copy(fontFamily = FontFamily.Monospace)
                else MaterialTheme.typography.titleLarge,
            )
            Text(s.position.detail, style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                if (!s.permission) {
                    OutlinedButton(onClick = s.askPermission, modifier = Modifier.heightIn(min = 48.dp)) { Text("Allow GPS") }
                } else if (!s.gpsOn) {
                    OutlinedButton(onClick = { s.openLocationSettings() }, modifier = Modifier.heightIn(min = 48.dp)) { Text("Turn on Location") }
                }
                TextButton(onClick = onOpenMap, modifier = Modifier.heightIn(min = 48.dp)) { Text("Open map") }
            }
        }
    }
}

@Composable
private fun MeshCard(onOpenMesh: () -> Unit) {
    val ctx = LocalContext.current
    val inbox = remember { MeshInbox.get(ctx) }
    val changes by inbox.changes.collectAsState()
    var unread by remember { mutableStateOf<Pair<Int, MeshMessage?>>(0 to null) }
    var access by remember { mutableStateOf(true) }
    LaunchedEffect(changes) { unread = inbox.unread(); access = MeshInbox.accessGranted(ctx) }
    Card(Modifier.fillMaxWidth().clickable(role = Role.Button, onClick = onOpenMesh)) {
        Column(Modifier.padding(16.dp).heightIn(min = 48.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
            Text("Mesh", style = MaterialTheme.typography.titleMedium, modifier = Modifier.semantics { heading() })
            Text(
                HomeText.mesh(access, unread.first, unread.second?.sender),
                style = MaterialTheme.typography.bodyLarge,
                fontWeight = if (unread.first > 0) FontWeight.Bold else FontWeight.Normal,
            )
        }
    }
}

/** Ask from Home: opens Ask and searches at once. */
@Composable
private fun QuickAsk(onAsk: (String) -> Unit) {
    var q by rememberSaveable { mutableStateOf("") }
    val go = { if (q.isNotBlank()) { onAsk(q.trim()); q = "" } }
    OutlinedTextField(
        value = q,
        onValueChange = { q = it },
        label = { Text("Ask a question") },
        singleLine = true,
        keyboardOptions = KeyboardOptions(imeAction = ImeAction.Search),
        keyboardActions = KeyboardActions(onSearch = { go() }),
        trailingIcon = { IconButton(onClick = go, enabled = q.isNotBlank()) { Icon(Icons.Filled.Search, contentDescription = "Ask") } },
        modifier = Modifier.fillMaxWidth(),
    )
}

/** Location and clock state shared by the status line and the position card; re-checked every 5 s. */
private class FieldState(
    val permission: Boolean,
    val gpsOn: Boolean,
    val position: HomeText.Position,
    val now: Long,
    val askPermission: () -> Unit,
    val openLocationSettings: () -> Unit,
)

@Composable
private fun rememberFieldState(): FieldState {
    val ctx = LocalContext.current
    val loc = remember { LocationSource.get(ctx) }
    val fix by loc.fix.collectAsState()
    var permission by remember { mutableStateOf(loc.hasPermission()) }
    var gpsOn by remember { mutableStateOf(gpsEnabled(ctx)) }
    var now by remember { mutableLongStateOf(SystemClock.elapsedRealtime()) }
    val ask = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
        permission = granted
        if (granted) loc.start()
    }
    LaunchedEffect(Unit) {
        while (true) {
            permission = loc.hasPermission()
            gpsOn = gpsEnabled(ctx)
            if (permission && gpsOn) loc.start()
            now = SystemClock.elapsedRealtime()
            delay(5_000)
        }
    }
    val age = fix?.let { f -> f.elapsedMs?.let { now - it } ?: (System.currentTimeMillis() - f.time) }
    return FieldState(
        permission, gpsOn, HomeText.position(permission, gpsOn, fix, age), now,
        askPermission = { ask.launch(Manifest.permission.ACCESS_FINE_LOCATION) },
        openLocationSettings = {
            runCatching {
                ctx.startActivity(Intent(android.provider.Settings.ACTION_LOCATION_SOURCE_SETTINGS).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
            }
        },
    )
}

private fun gpsEnabled(c: Context): Boolean =
    runCatching { (c.getSystemService(Context.LOCATION_SERVICE) as LocationManager).isProviderEnabled(LocationManager.GPS_PROVIDER) }
        .getOrDefault(false)

/** Percent and charging from Android's sticky battery broadcast (no permission). Null when Android doesn't say. */
private fun batteryOf(c: Context): Pair<Int?, Boolean> {
    val i = runCatching { c.registerReceiver(null, IntentFilter(Intent.ACTION_BATTERY_CHANGED)) }.getOrNull() ?: return null to false
    val level = i.getIntExtra(BatteryManager.EXTRA_LEVEL, -1)
    val scale = i.getIntExtra(BatteryManager.EXTRA_SCALE, -1)
    val status = i.getIntExtra(BatteryManager.EXTRA_STATUS, -1)
    val pct = if (level >= 0 && scale > 0) level * 100 / scale else null
    return pct to (status == BatteryManager.BATTERY_STATUS_CHARGING || status == BatteryManager.BATTERY_STATUS_FULL)
}
