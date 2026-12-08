package com.bastion.terminal.ui

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.FilledTonalButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.PathEffect
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalView
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.bastion.terminal.nav.LocationSource
import com.bastion.terminal.nav.Nav
import com.bastion.terminal.nav.Retrace
import com.bastion.terminal.nav.Trail
import com.bastion.terminal.nav.TrailSession
import java.util.Locale
import kotlin.math.cos
import kotlin.math.max

/** The trail page's words (`TrailTest` checks the promises they make and do not make). */
internal object TrailText {
    const val TITLE = "Trail"
    const val SUBTITLE = "Walk back the way you came"
    const val EMERGENCY = "Walk back the way I came"
    const val MEMORY_ONLY = "Kept in memory only, never saved. Closing BASTION or restarting the phone loses the trail."
    const val NONE = "No trail yet. Start one where you leave the car or camp, and BASTION records where you walk, " +
        "with the screen off too."
    const val START = "Start trail"
    const val RESUME = "Record more"
    const val STOP_RECORDING = "Stop recording"
    const val WALK_BACK = "Walk back"
    const val STOP_GUIDING = "Stop walking back"
    const val FORGET = "Forget trail"
    const val FORGET_ASK = "Forget this trail? It cannot be brought back."
    const val WAITING = "Waiting for a GPS fix…"
    const val ARRIVED = "You are back at the start of your trail."
    const val STRAIGHT = "No GPS fix on this stretch on the way out: the line here is straight, not the way you walked."
    const val NOT_KNOWN = "The arrow points straight at the next point of your trail. It does not know cliffs, rivers, " +
        "snow, closures or private land: follow your trail, not the straight line."
    const val FULL = "The trail is full and records no more points."

    private fun count(points: Int) = if (points == 1) "1 point" else "$points points"

    fun recording(points: Int, lengthM: Double) =
        "Recording: ${Nav.distanceText(lengthM)} so far, ${count(points)}. It keeps recording with the screen off."

    fun stopped(points: Int, lengthM: Double) = "Trail: ${Nav.distanceText(lengthM)}, ${count(points)}. Not recording."

    fun next(s: Retrace.Step) =
        "${Nav.distanceText(s.meters)} at ${String.format(Locale.US, "%03d", s.bearing)}° ${Nav.compass(s.bearing)}"

    fun toStart(s: Retrace.Step) = "${Nav.distanceText(s.toStartM)} along your trail to its start"

    fun off(s: Retrace.Step) = "You are ${Nav.distanceText(s.offTrailM)} from your trail. Go back to it."
}

/**
 * "Walk back the way I came" ([TrailSession]). Recording runs in the background service; this page starts and stops
 * it and, walking back, shows the next trail point, what is left to the start, and a sketch of the trail (north up).
 * While it guides with the page open, GPS asks for a fix every second, like the position page.
 */
@Composable
internal fun TrailScreen(onClose: () -> Unit) {
    val ctx = LocalContext.current
    val field = rememberFieldState()
    val session = remember { TrailSession.get(ctx) }
    val st by session.state.collectAsState()
    val loc = remember { LocationSource.get(ctx) }
    val route = remember { RouteSession.get(ctx) }
    val guiding = st.mode == TrailSession.Mode.RETRACING
    val rootView = LocalView.current
    DisposableEffect(guiding) {
        if (guiding) { rootView.keepScreenOn = true; loc.fast(true) }
        onDispose {
            if (guiding) {
                if (!route.navigating) loc.fast(false)
                rootView.keepScreenOn = route.navigating
            }
        }
    }
    var askForget by remember { mutableStateOf(false) }
    val dim = MaterialTheme.colorScheme.onSurfaceVariant

    Column(
        Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Column(Modifier.weight(1f)) {
                Text(TrailText.TITLE, style = MaterialTheme.typography.headlineMedium, fontWeight = FontWeight.Bold,
                    modifier = Modifier.semantics { heading() })
                Text(TrailText.SUBTITLE, style = MaterialTheme.typography.bodyMedium, color = dim)
            }
            TextButton(onClick = onClose, modifier = Modifier.heightIn(min = 56.dp)) { Text("Back", fontSize = 18.sp) }
        }
        Text(TrailText.MEMORY_ONLY, style = MaterialTheme.typography.bodyLarge, fontWeight = FontWeight.SemiBold)

        if (!field.permission) {
            FilledTonalButton(onClick = field.askPermission, modifier = Modifier.heightIn(min = 56.dp)) {
                Text(LocationPermission.action(field.locationBlocked))
            }
            if (field.locationBlocked) Text(LocationPermission.BLOCKED_HELP, style = MaterialTheme.typography.bodyMedium)
        } else if (!field.gpsOn) {
            FilledTonalButton(onClick = field.openLocationSettings, modifier = Modifier.heightIn(min = 56.dp)) { Text("Turn on Location") }
        }
        val ready = field.permission && field.gpsOn
        val has = st.points.isNotEmpty()

        when (st.mode) {
            TrailSession.Mode.OFF -> {
                Text(if (has) TrailText.stopped(st.points.size, st.lengthM) else TrailText.NONE, style = MaterialTheme.typography.titleMedium)
                if (has) {
                    Button(onClick = { session.walkBack() }, enabled = ready, modifier = Modifier.fillMaxWidth().heightIn(min = 72.dp)) {
                        Text(TrailText.WALK_BACK, fontSize = 22.sp, fontWeight = FontWeight.Bold)
                    }
                    OutlinedButton(onClick = { session.record() }, enabled = ready, modifier = Modifier.fillMaxWidth().heightIn(min = 56.dp)) {
                        Text(TrailText.RESUME, fontSize = 18.sp)
                    }
                    TextButton(onClick = { askForget = true }, modifier = Modifier.heightIn(min = 56.dp)) { Text(TrailText.FORGET) }
                } else {
                    Button(onClick = { session.record() }, enabled = ready, modifier = Modifier.fillMaxWidth().heightIn(min = 72.dp)) {
                        Text(TrailText.START, fontSize = 22.sp, fontWeight = FontWeight.Bold)
                    }
                }
            }
            TrailSession.Mode.RECORDING -> {
                Text(TrailText.recording(st.points.size, st.lengthM), style = MaterialTheme.typography.titleMedium)
                if (st.full) Text(TrailText.FULL, color = MaterialTheme.colorScheme.error)
                if (!has) Text(TrailText.WAITING, color = dim)
                Button(onClick = { session.walkBack() }, enabled = has, modifier = Modifier.fillMaxWidth().heightIn(min = 72.dp)) {
                    Text(TrailText.WALK_BACK, fontSize = 22.sp, fontWeight = FontWeight.Bold)
                }
                OutlinedButton(onClick = { session.stop() }, modifier = Modifier.fillMaxWidth().heightIn(min = 56.dp)) {
                    Text(TrailText.STOP_RECORDING, fontSize = 18.sp)
                }
            }
            TrailSession.Mode.RETRACING -> {
                val s = st.step
                when {
                    s == null -> Text(TrailText.WAITING, style = MaterialTheme.typography.titleLarge)
                    s.arrived -> Text(TrailText.ARRIVED, style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
                    else -> {
                        Text("Next point of your trail", style = MaterialTheme.typography.titleMedium, color = dim)
                        Text(TrailText.next(s), fontSize = 34.sp, lineHeight = 40.sp, fontWeight = FontWeight.Bold)
                        Text(TrailText.toStart(s), style = MaterialTheme.typography.titleMedium)
                        if (s.offTrail) Text(TrailText.off(s), style = MaterialTheme.typography.titleMedium, color = MaterialTheme.colorScheme.error)
                        if (s.straight) Text(TrailText.STRAIGHT, style = MaterialTheme.typography.bodyLarge, color = MaterialTheme.colorScheme.error)
                    }
                }
                Text(TrailText.NOT_KNOWN, style = MaterialTheme.typography.bodyMedium)
                OutlinedButton(onClick = { session.stop() }, modifier = Modifier.fillMaxWidth().heightIn(min = 56.dp)) {
                    Text(TrailText.STOP_GUIDING, fontSize = 18.sp)
                }
            }
        }
        if (has) TrailSketch(st.points, field.fix?.takeIf { field.permission }, st.step)
    }

    if (askForget) {
        AlertDialog(
            onDismissRequest = { askForget = false },
            text = { Text(TrailText.FORGET_ASK) },
            confirmButton = { TextButton(onClick = { askForget = false; session.forget() }) { Text(TrailText.FORGET) } },
            dismissButton = { TextButton(onClick = { askForget = false }) { Text("Keep it") } },
        )
    }
}

/**
 * The trail drawn to fit, north up: start green, the stretch with no fixes dashed, the next point ringed, you blue.
 * A sketch for direction only; it is not a map.
 */
@Composable
private fun TrailSketch(points: List<Trail.Point>, me: Nav.Fix?, step: Retrace.Step?) {
    val ink = MaterialTheme.colorScheme.onSurface
    val lat0 = points[0].lat
    val k = cos(Math.toRadians(lat0))
    val xs = points.map { it.lon * k } + listOfNotNull(me?.lon?.times(k))
    val ys = points.map { it.lat } + listOfNotNull(me?.lat)
    val minX = xs.min(); val maxX = xs.max(); val minY = ys.min(); val maxY = ys.max()
    val span = max(max(maxX - minX, maxY - minY), 50.0 / 111_320.0)
    Text("Sketch, north up (start green, you blue)", style = MaterialTheme.typography.labelLarge)
    Canvas(
        Modifier.fillMaxWidth().aspectRatio(1f).semantics { contentDescription = "Sketch of your trail, north up" },
    ) {
        val pad = 16.dp.toPx()
        val w = size.minDimension - 2 * pad
        fun at(lat: Double, lon: Double) = Offset(
            (pad + ((lon * k - minX) + (span - (maxX - minX)) / 2) / span * w).toFloat(),
            (pad + ((maxY - lat) + (span - (maxY - minY)) / 2) / span * w).toFloat(),
        )
        val dash = PathEffect.dashPathEffect(floatArrayOf(8.dp.toPx(), 6.dp.toPx()))
        for (i in 1 until points.size) {
            val a = points[i - 1]; val b = points[i]
            drawLine(
                Color(0xFFE65100), at(a.lat, a.lon), at(b.lat, b.lon), strokeWidth = 4.dp.toPx(),
                pathEffect = if (b.gapBefore) dash else null,
            )
        }
        drawCircle(Color(0xFF2E7D32), 8.dp.toPx(), at(points[0].lat, points[0].lon))
        if (step != null && !step.arrived) drawCircle(ink, 9.dp.toPx(), at(step.toLat, step.toLon), style = androidx.compose.ui.graphics.drawscope.Stroke(3.dp.toPx()))
        me?.let { drawCircle(Color(0xFF1565C0), 7.dp.toPx(), at(it.lat, it.lon)) }
    }
}
