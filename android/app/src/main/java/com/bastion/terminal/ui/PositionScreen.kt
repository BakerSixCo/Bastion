package com.bastion.terminal.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.FilledTonalButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalView
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.bastion.terminal.mesh.MeshBridge
import com.bastion.terminal.nav.LocationSource

/**
 * The EMERGENCY screen's "My position" page (texts and rules in [PositionText]). GPS asks for a fix every second while
 * it is open, and the screen stays on, so a grid read out to a rescuer is current. Nothing is sent without the user's
 * tap, and then only handed to Meshtastic, where the user presses Send.
 */
@Composable
internal fun PositionScreen(onClose: () -> Unit) {
    val ctx = LocalContext.current
    val field = rememberFieldState()
    val loc = remember { LocationSource.get(ctx) }
    val route = remember { RouteSession.get(ctx) }
    val rootView = LocalView.current
    DisposableEffect(Unit) {
        rootView.keepScreenOn = true
        loc.fast(true)
        onDispose {
            // Turn-by-turn keeps its own fast GPS and screen-on.
            if (!route.navigating) loc.fast(false)
            rootView.keepScreenOn = route.navigating
        }
    }
    val installed = remember { MeshBridge.isInstalled(ctx) }
    var note by remember { mutableStateOf<String?>(null) }
    val p = field.position
    // The fix is shown only when BASTION may use GPS, like Home's position card.
    val fix = field.fix?.takeIf { field.permission }
    val dim = MaterialTheme.colorScheme.onSurfaceVariant

    Column(
        Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Text(PositionText.TITLE, style = MaterialTheme.typography.headlineMedium, color = EmergencyRed,
                fontWeight = FontWeight.Bold, modifier = Modifier.weight(1f).semantics { heading() })
            TextButton(onClick = onClose, modifier = Modifier.heightIn(min = 56.dp)) { Text("Back", fontSize = 18.sp) }
        }
        Text(HomeText.positionTitle(p), style = MaterialTheme.typography.titleMedium)
        if (fix != null) {
            if (p.grid) {
                Text(
                    p.main, fontSize = 34.sp, lineHeight = 40.sp, fontFamily = FontFamily.Monospace,
                    fontWeight = if (p.current) FontWeight.Bold else FontWeight.Normal,
                    color = if (p.current) MaterialTheme.colorScheme.onSurface else dim,
                    modifier = Modifier.semantics { contentDescription = HomeText.spokenGrid(p.main) },
                )
            }
            PositionText.latLonLines(fix.lat, fix.lon).forEach {
                Text(it, fontSize = 28.sp, fontFamily = FontFamily.Monospace, color = if (p.current) MaterialTheme.colorScheme.onSurface else dim)
            }
            if (!p.grid) Text(p.main, style = MaterialTheme.typography.titleMedium)
        } else {
            Text(p.main, style = MaterialTheme.typography.titleLarge)
        }
        Text(p.detail, style = MaterialTheme.typography.bodyLarge, color = dim)
        if (!field.gpsOn) {
            FilledTonalButton(onClick = field.openLocationSettings, modifier = Modifier.heightIn(min = 56.dp)) { Text("Turn on Location") }
        } else if (!field.permission) {
            FilledTonalButton(onClick = field.askPermission, modifier = Modifier.heightIn(min = 56.dp)) {
                Text(LocationPermission.action(field.locationBlocked))
            }
        }

        val message = PositionText.message(fix, field.ageMs.takeIf { field.gpsOn })
        if (installed) {
            Button(
                onClick = { note = if (MeshBridge.share(ctx, message)) PositionText.HANDED else PositionText.SHARE_FAILED },
                modifier = Modifier.fillMaxWidth().heightIn(min = 80.dp),
                colors = ButtonDefaults.buttonColors(containerColor = EmergencyRed, contentColor = Color.White),
            ) {
                Column(horizontalAlignment = Alignment.CenterHorizontally) {
                    Text(PositionText.SEND, fontSize = 24.sp, fontWeight = FontWeight.Bold)
                    Text(PositionText.SEND_HOW, fontSize = 14.sp, textAlign = TextAlign.Center)
                }
            }
            Text("Message: $message", style = MaterialTheme.typography.bodyMedium, color = dim)
        } else {
            Text(PositionText.NO_MESHTASTIC, style = MaterialTheme.typography.bodyLarge)
        }
        if (fix != null) {
            OutlinedButton(
                onClick = { note = HomeClipboard.copy(ctx, PositionText.position(fix)) ?: note },
                modifier = Modifier.fillMaxWidth().heightIn(min = 56.dp),
            ) { Text(PositionText.COPY, fontSize = 18.sp) }
        }
        note?.let { Text(it, style = MaterialTheme.typography.bodyLarge, fontWeight = FontWeight.SemiBold) }
        Text(PositionText.NOT_RESCUE, style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.Bold)
        Text(PositionText.REAL_RESCUE, style = MaterialTheme.typography.bodyLarge)
    }
}
