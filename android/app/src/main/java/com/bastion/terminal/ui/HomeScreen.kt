package com.bastion.terminal.ui

import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.location.LocationManager
import android.os.BatteryManager
import android.os.SystemClock
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.imePadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.KeyboardArrowRight
import androidx.compose.material.icons.filled.Search
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Card
import androidx.compose.material3.FilledTonalButton
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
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
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.bastion.terminal.guide.Flow
import com.bastion.terminal.guide.FlowSession
import com.bastion.terminal.guide.FlowStore
import com.bastion.terminal.guide.GuideText
import com.bastion.terminal.mesh.MeshInbox
import com.bastion.terminal.nav.LocationSource
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.withContext

/**
 * Home, field first (`nav-home-1`, owner 11-30; review `docs/home-review-2026-12-01.md`): the emergency guides, then
 * battery/GPS/radio, the apps, then where you are, what came in over the mesh, and a library search box. Setup lives in
 * Settings behind the gear. Every state is honest ([HomeText]). Short messages ("Removed X.") go to [onMessage], which
 * the app shell shows as a Material snackbar.
 */
@Composable
fun HomeScreen(
    modifier: Modifier = Modifier,
    onEmergency: () -> Unit = {},
    onOpenMap: () -> Unit = {},
    onOpenMesh: () -> Unit = {},
    onOpenTrail: () -> Unit = {},
    onAsk: (String) -> Unit = {},
    onMessage: (String) -> Unit = {},
    onUndoable: (String, () -> Unit) -> Unit = { m, _ -> onMessage(m) },
) {
    val field = rememberFieldState()
    val act: @Composable () -> Unit = {
        // TAK team alerts and CASEVAC requests come first: someone on the team needs help now.
        TeamAlertBanner(onOpenMap = onOpenMap)
        EmergencySection(onEmergency)
        StatusLine(field)
        AppsGrid(onMessage = onMessage, onUndoable = onUndoable)
    }
    val know: @Composable () -> Unit = {
        PositionCard(field, onOpenMap, onOpenTrail, onMessage)
        MeshCard(onOpenMesh)
        QuickAsk(onAsk)
    }
    val gap = Arrangement.spacedBy(16.dp)
    BoxWithConstraints(modifier.fillMaxSize()) {
        // imePadding: the keyboard shortens the scrolling area instead of covering the Ask box at the bottom (the app
        // shell marks the bars' space as used, so only the part of the keyboard above them is added).
        // Material 3 window size classes: from 600 dp wide (a phone sideways, a tablet) two panes, so the emergency
        // button and the position are both on screen without scrolling.
        if (maxWidth >= 600.dp) {
            Row(Modifier.fillMaxSize().imePadding().verticalScroll(rememberScrollState()).padding(16.dp), horizontalArrangement = gap) {
                Column(Modifier.weight(1f), verticalArrangement = gap) { act() }
                Column(Modifier.weight(1f), verticalArrangement = gap) { know() }
            }
        } else {
            Column(Modifier.fillMaxSize().imePadding().verticalScroll(rememberScrollState()).padding(16.dp), verticalArrangement = gap) {
                act()
                know()
            }
        }
    }
}

/**
 * The red EMERGENCY button, then one big button per approved step-by-step guide. None ships yet; until one does, the
 * button opens the official emergency pages (EmergencyScreen), and the line under it says so. Home stays field-first:
 * the tiles live behind the button, not here (`docs/home-review-2026-12-01.md`).
 */
@Composable
private fun EmergencySection(onEmergency: () -> Unit) {
    val ctx = LocalContext.current
    var guides by remember { mutableStateOf<List<Flow>?>(null) }
    LaunchedEffect(Unit) { guides = withContext(Dispatchers.IO) { FlowStore.load(ctx).flows.filter { it.entry && !it.test } } }
    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        EmergencyButton(onEmergency)
        val g = guides
        when {
            // A line while loading, so what is below does not jump under a finger when the guides arrive.
            g == null -> Text("Loading guides…", style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
            g.isEmpty() -> Text(GuideText.HOME_LINE, style = MaterialTheme.typography.bodyMedium)
            else -> g.forEach { f ->
                Button(
                    onClick = { FlowSession.get(ctx).open(f); onEmergency() },
                    modifier = Modifier.fillMaxWidth().heightIn(min = 64.dp),
                    colors = ButtonDefaults.buttonColors(containerColor = EmergencyRed, contentColor = Color.White),
                ) { Text(f.title, fontSize = 20.sp, fontWeight = FontWeight.Bold, textAlign = TextAlign.Center) }
            }
        }
    }
}

/**
 * Battery, GPS, radio. "Unknown" where BASTION cannot tell. Each item wraps whole at large font sizes; a low battery
 * is said in words and marked in colour (never colour alone); a screen reader hears one sentence.
 */
@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun StatusLine(s: FieldState) {
    val ctx = LocalContext.current
    val battery = remember(s.now) { batteryOf(ctx) }
    val batteryText = HomeText.battery(battery.first, battery.second)
    val gpsText = HomeText.gps(s.permission, s.gpsOn, s.position.current)
    FlowRow(
        Modifier.fillMaxWidth().clearAndSetSemantics { contentDescription = HomeText.statusSpoken(batteryText, gpsText) },
        horizontalArrangement = Arrangement.spacedBy(20.dp),
        verticalArrangement = Arrangement.spacedBy(4.dp),
    ) {
        StatusItem(batteryText, warn = HomeText.batteryLow(battery.first, battery.second))
        StatusItem(gpsText)
        StatusItem(HomeText.RADIO)
    }
}

@Composable
private fun StatusItem(text: String, warn: Boolean = false) {
    Text(
        text,
        style = MaterialTheme.typography.bodyLarge,
        fontWeight = if (warn) FontWeight.Bold else FontWeight.Normal,
        color = if (warn) MaterialTheme.colorScheme.error else MaterialTheme.colorScheme.onSurfaceVariant,
    )
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun PositionCard(s: FieldState, onOpenMap: () -> Unit, onOpenTrail: () -> Unit, onMessage: (String) -> Unit) {
    val p = s.position
    val ctx = LocalContext.current
    Card(Modifier.fillMaxWidth()) {
        Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
            Text(HomeText.positionTitle(p), style = MaterialTheme.typography.titleMedium, modifier = Modifier.semantics { heading() })
            if (p.grid) {
                // A current grid is bold and bright; a last-known one is headed "Last known position" and dimmed.
                Text(
                    p.main,
                    style = MaterialTheme.typography.headlineSmall.copy(fontFamily = FontFamily.Monospace),
                    fontWeight = if (p.current) FontWeight.Bold else FontWeight.Normal,
                    color = if (p.current) MaterialTheme.colorScheme.onSurface else MaterialTheme.colorScheme.onSurfaceVariant,
                    modifier = Modifier.semantics { contentDescription = HomeText.spokenGrid(p.main) },
                )
            } else {
                Text(p.main, style = MaterialTheme.typography.titleLarge)
            }
            Text(p.detail, style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
            if (!s.permission && s.locationBlocked) {
                Text(LocationPermission.BLOCKED_HELP, style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
            FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                if (!s.permission) {
                    FilledTonalButton(onClick = s.askPermission, modifier = Modifier.heightIn(min = 48.dp)) {
                        Text(LocationPermission.action(s.locationBlocked))
                    }
                } else if (!s.gpsOn) {
                    FilledTonalButton(onClick = { s.openLocationSettings() }, modifier = Modifier.heightIn(min = 48.dp)) { Text("Turn on Location") }
                }
                TextButton(onClick = onOpenMap, modifier = Modifier.heightIn(min = 48.dp)) { Text("Open map") }
                // Retrace trail ("walk back the way I came"); says when one is recording.
                val trail by remember { com.bastion.terminal.nav.TrailSession.get(ctx) }.state.collectAsState()
                TextButton(onClick = onOpenTrail, modifier = Modifier.heightIn(min = 48.dp)) {
                    Text(if (trail.mode == com.bastion.terminal.nav.TrailSession.Mode.OFF) TrailText.TITLE else "${TrailText.TITLE} (on)")
                }
                if (p.grid) {
                    // A grid is read out or typed elsewhere (ATAK, a message): copy it, with its age when it is old.
                    TextButton(
                        onClick = { HomeClipboard.copy(ctx, HomeText.gridToCopy(p))?.let(onMessage) },
                        modifier = Modifier.heightIn(min = 48.dp),
                    ) { Text("Copy grid") }
                }
            }
        }
    }
}

/** New mesh messages; the whole card opens Mesh (a Material 3 clickable card, with an arrow to show it). */
@Composable
private fun MeshCard(onOpenMesh: () -> Unit) {
    val ctx = LocalContext.current
    val inbox = remember { MeshInbox.get(ctx) }
    val changes by inbox.changes.collectAsState()
    // Null until the inbox is read: "No new messages" is never shown as a guess.
    var state by remember { mutableStateOf<Triple<Boolean, Int, String?>?>(null) }
    LaunchedEffect(changes) {
        val unread = inbox.unread()
        state = Triple(MeshInbox.accessGranted(ctx), unread.first, unread.second?.sender)
    }
    val st = state
    val fresh = st != null && st.first && st.second > 0
    Card(onClick = onOpenMesh, modifier = Modifier.fillMaxWidth()) {
        Row(Modifier.padding(16.dp).heightIn(min = 48.dp), verticalAlignment = Alignment.CenterVertically) {
            Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                Text("Mesh", style = MaterialTheme.typography.titleMedium)
                Text(
                    if (st == null) HomeText.MESH_CHECKING else HomeText.mesh(st.first, st.second, st.third),
                    style = MaterialTheme.typography.bodyLarge,
                    fontWeight = if (fresh) FontWeight.Bold else FontWeight.Normal,
                    color = if (fresh) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.onSurface,
                )
            }
            Icon(Icons.AutoMirrored.Filled.KeyboardArrowRight, contentDescription = null, tint = MaterialTheme.colorScheme.onSurfaceVariant)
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
        // Library passage search, not an answer (owner 12-07: Guides replace Ask; nothing on the phone answers questions).
        label = { Text(GuideText.SEARCH_LIBRARY) },
        singleLine = true,
        keyboardOptions = KeyboardOptions(imeAction = ImeAction.Search),
        keyboardActions = KeyboardActions(onSearch = { go() }),
        trailingIcon = { IconButton(onClick = go, enabled = q.isNotBlank()) { Icon(Icons.Filled.Search, contentDescription = "Search") } },
        modifier = Modifier.fillMaxWidth(),
    )
}

/** Location and clock state shared by the status line, the position card and the EMERGENCY position page; re-checked every 5 s. */
internal class FieldState(
    val permission: Boolean,
    val gpsOn: Boolean,
    val position: HomeText.Position,
    val now: Long,
    /** Turned down for good: "Allow GPS" opens BASTION's page in Phone settings ([rememberLocationAsk]). */
    val locationBlocked: Boolean,
    val askPermission: () -> Unit,
    val openLocationSettings: () -> Unit,
    /** The fix itself and how old it is (null without one), for the EMERGENCY position page ([PositionText]). */
    val fix: com.bastion.terminal.nav.Nav.Fix? = null,
    val ageMs: Long? = null,
)

@Composable
internal fun rememberFieldState(): FieldState {
    val ctx = LocalContext.current
    val loc = remember { LocationSource.get(ctx) }
    val fix by loc.fix.collectAsState()
    var permission by remember { mutableStateOf(loc.hasPermission()) }
    var gpsOn by remember { mutableStateOf(gpsEnabled(ctx)) }
    var now by remember { mutableLongStateOf(SystemClock.elapsedRealtime()) }
    val ask = rememberLocationAsk(onGranted = { permission = true; loc.start() })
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
        locationBlocked = ask.blocked,
        askPermission = { ask.ask() },
        openLocationSettings = {
            runCatching {
                ctx.startActivity(Intent(android.provider.Settings.ACTION_LOCATION_SOURCE_SETTINGS).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
            }
        },
        fix = fix,
        ageMs = age,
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

/**
 * Copies text to the clipboard. Android 13 and later show their own "Copied" confirmation, so BASTION says nothing
 * there (Android's guidance: no duplicate notice); before 13 it returns a short message for the snackbar.
 */
internal object HomeClipboard {
    fun copy(c: Context, text: String?): String? {
        if (text == null) return null
        val ok = runCatching {
            (c.getSystemService(Context.CLIPBOARD_SERVICE) as android.content.ClipboardManager)
                .setPrimaryClip(android.content.ClipData.newPlainText("MGRS grid", text))
        }.isSuccess
        return when {
            !ok -> "Could not copy the grid."
            android.os.Build.VERSION.SDK_INT >= android.os.Build.VERSION_CODES.TIRAMISU -> null
            else -> "Grid copied."
        }
    }
}
