package com.bastion.terminal.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Card
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import com.bastion.terminal.link.LinkClient
import kotlinx.coroutines.launch
import com.bastion.terminal.link.TakContact
import java.util.Locale

/**
 * Units and TAK chat, straight from the Meshtastic app's local TAK server on
 * this phone. Honest about every state: not set up, server off, refused.
 */
/** What the TAK package picker shows: zip files only (a data package is a .zip; some file apps label it octet-stream). */
internal val TAK_PACKAGE_TYPES = arrayOf("application/zip", "application/x-zip-compressed", "application/octet-stream")

@OptIn(ExperimentalLayoutApi::class)
@Composable
fun TakCard() {
    val ctx = LocalContext.current
    val link = remember { LinkClient.get(ctx) }
    val state by link.state.collectAsState()
    val contacts by link.contacts.collectAsState()
    val chats by link.chats.collectAsState()
    val drawings by link.drawings.collectAsState()
    val alerts by link.alerts.collectAsState()
    LaunchedEffect(Unit) { link.start() }
    val loc = remember { com.bastion.terminal.nav.LocationSource.get(ctx) }
    val me by loc.fix.collectAsState()
    // Precise and approximate together (Android 12+ drops a request for precise alone); Phone settings once turned down.
    val locPermission = rememberLocationAsk(onGranted = { loc.start() })
    LaunchedEffect(Unit) { loc.start() }
    var draft by rememberSaveable { mutableStateOf("") }
    var note by remember { mutableStateOf<String?>(null) }
    val scope = androidx.compose.runtime.rememberCoroutineScope()
    val picker = androidx.activity.compose.rememberLauncherForActivityResult(
        androidx.activity.result.contract.ActivityResultContracts.OpenDocument()
    ) { uri -> if (uri != null) scope.launch { note = link.importPackage(uri) } }
    val saver = androidx.activity.compose.rememberLauncherForActivityResult(
        androidx.activity.result.contract.ActivityResultContracts.CreateDocument("application/zip")
    ) { uri -> if (uri != null) scope.launch { note = link.exportForAtak(uri) } }

    Card(Modifier.fillMaxWidth()) {
        Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
            StatusTitle("Units and TAK", state.connected, okWord = "connected", notWord = "not connected")
            Text(
                when (state.state) {
                    "not_set_up" -> "Not set up. In Meshtastic → Settings → Advanced → TAK Server: switch on the server " +
                        "and “Mesh to CoT Converter”, tap “Export TAK Data Package”, then import that .zip here."
                    "connecting" -> "Connecting to the Meshtastic app's local TAK server…"
                    "connected" -> "Connected to the TAK server on this phone. Positions come from Meshtastic's " +
                        "“Mesh to CoT Converter” and from ATAK users on your TAK channel."
                    "idle" -> "Starting…"
                    else -> "Not connected. " + state.detail
                },
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
            // Wraps at large font sizes; a Row squeezed "Forget" until the word broke (FontScaleUiTest at 200%).
            FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                if (!state.connected) OutlinedButton(onClick = {
                    note = null
                    // Only .zip files: "*/*" listed every file on the phone and the package had to be found in a long
                    // list (S24+ 12-02).
                    try { picker.launch(TAK_PACKAGE_TYPES) } catch (_: android.content.ActivityNotFoundException) {
                        note = "This phone has no file picker app."
                    }
                }) { Text(if (state.state == "not_set_up") "Import TAK data package" else "Re-import package") }
                if (state.state != "not_set_up") androidx.compose.material3.TextButton(onClick = { link.forget() }) { Text("Forget") }
            }
            if (state.state != "not_set_up" && link.canExportForAtak()) {
                // One tap: hands the package to ATAK on this phone (standard Android share to one app).
                OutlinedButton(onClick = {
                    note = null
                    scope.launch {
                        val i = link.sendToAtakIntent()
                        note = when {
                            i == null -> "ATAK is not installed on this phone."
                            runCatching { ctx.startActivity(i) }.isSuccess -> "Sent to ATAK. It connects to Meshtastic by itself."
                            else -> "ATAK did not accept the package."
                        }
                    }
                }) { Text("Send to ATAK") }
                OutlinedButton(onClick = {
                    note = null
                    try { saver.launch("BASTION_ATAK_package.zip") } catch (_: android.content.ActivityNotFoundException) {
                        note = "This phone has no file picker app."
                    }
                }) { Text("Save package for ATAK") }
                Text(
                    "ATAK ignores the package as Meshtastic exports it; BASTION makes a copy ATAK accepts. Send it once.",
                    style = MaterialTheme.typography.labelSmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
                note?.let { if (state.connected) Text(it, style = MaterialTheme.typography.labelSmall) }
            }
            Text(
                "This is BASTION's only network connection, and it stays inside this phone (127.0.0.1).",
                style = MaterialTheme.typography.labelSmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
            if (!state.connected) note?.let { Text(it, style = MaterialTheme.typography.labelSmall) }
            if (state.connected) {
                val here = me
                Text(
                    when {
                        here != null -> "You: " + String.format(Locale.US, "%.5f, %.5f", here.lat, here.lon) +
                            (here.accuracyM?.let { " (±${it.toInt()} m)" } ?: "") + ". Distances and bearings are from here."
                        !loc.hasPermission() -> "BASTION doesn't know where this phone is, so it can't give distances."
                        else -> "Waiting for a GPS fix…"
                    },
                    style = MaterialTheme.typography.bodySmall,
                )
                if (here == null && !loc.hasPermission()) OutlinedButton(onClick = {
                    locPermission.ask()
                }) { Text(if (locPermission.blocked) "Allow location in Phone settings" else "Use this phone's location") }
                Text("Units and markers (${contacts.size})", style = MaterialTheme.typography.labelLarge)
                if (contacts.isEmpty()) Text(
                    "None reported yet. Nodes appear when they send a position.",
                    style = MaterialTheme.typography.bodySmall,
                )
                contacts.take(30).forEach { c -> ContactRow(c, here) }
                // Every alert heard, including ones hidden from Home, until cancelled or a day old.
                if (alerts.isNotEmpty()) {
                    HorizontalDivider()
                    Text("Team alerts (${alerts.size})", style = MaterialTheme.typography.labelLarge)
                    alerts.forEach { a ->
                        Text(TeamAlertText.alertTitle(a) + (if (a.dismissed) " (hidden on Home)" else ""), style = MaterialTheme.typography.bodyMedium)
                        Text(TeamAlertText.alertDetail(a, here, System.currentTimeMillis()), style = MaterialTheme.typography.labelSmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant)
                    }
                }
                if (drawings.isNotEmpty()) {
                    HorizontalDivider()
                    Text("Routes and shapes (${drawings.size}), drawn on the map", style = MaterialTheme.typography.labelLarge)
                    drawings.take(30).forEach { d ->
                        val now = System.currentTimeMillis()
                        Text("${d.name} — ${d.kind.label}" + (d.radiusM?.let { " ${com.bastion.terminal.nav.Nav.distanceText(it)} radius" } ?: ""),
                            style = MaterialTheme.typography.bodyMedium)
                        Text("heard ${com.bastion.terminal.nav.Nav.ageText(d.seenAt, now)}" +
                            (if (d.staleAt != null && now > d.staleAt) " · old (past its stale time)" else "") +
                            (d.remarks?.let { " · notes: $it" } ?: ""),
                            style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    }
                    Text("Edit routes and shapes in ATAK. To go somewhere, BASTION's map computes its own route.",
                        style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                }
                // Team alerts vibrate slowly and quietly, with no sound (owner 12-01); this lets the person feel it.
                OutlinedButton(onClick = {
                    note = if (com.bastion.terminal.link.TeamAlertNotifier.sample(ctx)) null
                    else "BASTION may not show notifications: allow them in the phone's settings for BASTION."
                }) { Text("Feel the team alert vibration") }
                Text("Alerts vibrate slowly for about ten seconds, with no sound, like an alarm (also on Mute). Turning off team alerts in the phone's notification settings stops it.",
                    style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                // Measured 12-01: Meshtastic drops alerts, markers and shapes for radios older than 2.8 ("legacy v1").
                Text("Alerts, markers, routes, shapes and CASEVAC cross the mesh only when every radio has firmware 2.8.1 or newer. " +
                    "Older radios carry positions and chat only.",
                    style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                HorizontalDivider()
                Text("TAK chat", style = MaterialTheme.typography.labelLarge)
                chats.take(20).forEach { m ->
                    Text("${m.sender}: ${m.text}", style = MaterialTheme.typography.bodyMedium)
                }
                OutlinedTextField(
                    value = draft, onValueChange = { draft = it; note = null },
                    label = { Text("Message to TAK users") }, modifier = Modifier.fillMaxWidth(),
                )
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    OutlinedButton(
                        enabled = draft.isNotBlank(),
                        onClick = {
                            if (link.sendChat(draft.trim())) draft = "" else note = "Not sent — the TAK server isn't connected."
                        },
                    ) { Text("Send TAK chat") }
                }
                Text(
                    "TAK chat reaches ATAK/iTAK users on your TAK channel. People with only the Meshtastic app " +
                        "don't see it — use “Write message” for them.",
                    style = MaterialTheme.typography.labelSmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
                note?.let { Text(it, style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.error) }
            }
        }
    }
}

@Composable
private fun ContactRow(c: TakContact, me: com.bastion.terminal.nav.Nav.Fix?) {
    val seen = com.bastion.terminal.nav.Nav.ageText(c.seenAt, System.currentTimeMillis())
    // Distance and bearing are computed (nav/Nav), never generated by the model.
    val leg = com.bastion.terminal.nav.Nav.legText(me, c)
    Column {
        Text(
            c.callsign + (leg?.let { " — $it" } ?: ""),
            style = MaterialTheme.typography.bodyMedium,
        )
        Text(
            (if (c.hasPosition) String.format(Locale.US, "%.5f, %.5f", c.lat, c.lon) else "no position") +
                (c.accuracyM?.let { " ±${Math.round(it)} m" } ?: "") +
                " · seen $seen" + (if (c.isStale(System.currentTimeMillis())) " · STALE (last known position)" else "") +
                (if (c.affiliation != com.bastion.terminal.link.Affiliation.FRIEND) " · ${c.affiliation.label}" else "") +
                (c.team?.let { " · $it" } ?: "") + (c.battery?.let { " · $it%" } ?: "") +
                (if (c.isMeshNode) " · mesh node" else "") + (c.remarks?.let { " · notes: ${it.take(200)}" } ?: ""),
            style = MaterialTheme.typography.labelSmall,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
    }
}
