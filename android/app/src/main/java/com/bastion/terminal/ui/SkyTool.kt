package com.bastion.terminal.ui

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.widthIn
import androidx.compose.material3.Card
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableLongStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.drawText
import androidx.compose.ui.text.rememberTextMeasurer
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.bastion.terminal.nav.LocationSource
import com.bastion.terminal.nav.SkyReport
import kotlinx.coroutines.delay
import java.time.ZoneId
import kotlin.math.cos
import kotlin.math.sin

/**
 * Sky: the pole, the star patterns used to find direction, the moon and the day's light, computed for this place and
 * moment (owner 12-01). A north-up chart of the sky (horizon at the edge, overhead in the middle) and plain lines.
 * [onRead] runs an Ask search so the method comes from the library's manuals, not from text written here.
 */
@Composable
fun SkyTool(modifier: Modifier = Modifier, onRead: (String) -> Unit = {}) {
    val ctx = LocalContext.current
    val location = remember { LocationSource.get(ctx) }
    val fix by location.fix.collectAsState()
    var hasGps by remember { androidx.compose.runtime.mutableStateOf(location.hasPermission()) }
    val askGps = rememberLocationAsk(onGranted = { hasGps = true })
    LaunchedEffect(hasGps) { if (hasGps) location.start() }
    var now by remember { mutableLongStateOf(System.currentTimeMillis()) }
    LaunchedEffect(Unit) { while (true) { delay(30_000); now = System.currentTimeMillis() } }

    Card(modifier.fillMaxWidth()) {
        Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Text("Sky: stars, moon and light", style = MaterialTheme.typography.titleMedium, modifier = Modifier.semantics { heading() })
            val f = fix
            if (f == null) {
                Text(if (hasGps) "Waiting for a GPS position…" else "The sky depends on where you are: allow GPS.",
                    style = MaterialTheme.typography.bodyMedium)
                if (!hasGps) OutlinedButton(onClick = { askGps.ask() }) { Text(LocationPermission.action(askGps.blocked)) }
                return@Column
            }
            val report = remember(now, f.lat, f.lon) { SkyReport.build(now, f.lat, f.lon, ZoneId.systemDefault()) }
            SkyChart(report, Modifier.fillMaxWidth().widthIn(max = 420.dp).aspectRatio(1f))
            report.lines.forEach { Text(it, style = MaterialTheme.typography.bodyMedium) }
            Text(SkyReport.LIMITS, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
            OutlinedButton(onClick = { onRead("find north at night stars") }) { Text("How to use the stars: read the manuals") }
        }
    }
}

@Composable
private fun SkyChart(r: SkyReport.Report, modifier: Modifier) {
    val text = rememberTextMeasurer()
    val ink = MaterialTheme.colorScheme.onSurface
    val faint = MaterialTheme.colorScheme.outline
    val accent = MaterialTheme.colorScheme.primary
    val night = Color(0xFF0E1A2B)
    val star = Color(0xFFF4F1E8)
    val moonColor = Color(0xFFE8D9A8)
    val visible = r.patterns.sumOf { p -> p.dots.count { it.altitude > 0 } }
    Canvas(modifier.semantics {
        contentDescription = "Sky chart, north at the top. " + r.lines.take(4).joinToString(" ") + " $visible pattern stars above the horizon."
    }) {
        val c = Offset(size.width / 2, size.height / 2)
        val radius = size.minDimension / 2 - 22.dp.toPx()
        fun at(az: Double, alt: Double): Offset {
            val rr = radius * ((90 - alt) / 90).toFloat()
            val a = Math.toRadians(az)
            return Offset(c.x + rr * sin(a).toFloat(), c.y - rr * cos(a).toFloat())
        }
        drawCircle(night, radius, c)
        for (alt in listOf(30.0, 60.0)) drawCircle(faint.copy(alpha = 0.5f), radius * ((90 - alt) / 90).toFloat(), c, style = Stroke(1f))
        drawCircle(faint, radius, c, style = Stroke(2f))
        val label = TextStyle(color = ink, fontSize = 13.sp)
        for ((name, az) in listOf("N" to 0.0, "E" to 90.0, "S" to 180.0, "W" to 270.0)) {
            // Just outside the horizon ring, inside the canvas (the 22 dp margin).
            val a = Math.toRadians(az)
            val rr = radius + 11.dp.toPx()
            val p = Offset(c.x + rr * sin(a).toFloat(), c.y - rr * cos(a).toFloat())
            val m = text.measure(name, label)
            drawText(m, topLeft = Offset(p.x - m.size.width / 2, p.y - m.size.height / 2))
        }
        val small = TextStyle(color = star.copy(alpha = 0.9f), fontSize = 11.sp)
        for (p in r.patterns) {
            for ((i, j) in p.lines) {
                val a = p.dots[i]; val b = p.dots[j]
                if (a.altitude > 0 && b.altitude > 0) drawLine(star.copy(alpha = 0.45f), at(a.azimuth, a.altitude), at(b.azimuth, b.altitude), 1.5f)
            }
            for (d in p.dots.filter { it.altitude > 0 }) drawCircle(star, (5.5f - d.mag.toFloat()).coerceIn(1.5f, 5f).dp.toPx() / 2, at(d.azimuth, d.altitude))
            // The name sits beyond the pattern's outermost star, pushed away from the centre, so it covers no star.
            p.dots.filter { it.altitude > 0 }.minByOrNull { it.altitude }?.let { low ->
                val m = text.measure(p.name, small)
                val o = at(low.azimuth, low.altitude)
                val dx = o.x - c.x; val dy = o.y - c.y
                val len = kotlin.math.hypot(dx, dy).coerceAtLeast(1f)
                val push = 14.dp.toPx()
                val q = Offset(o.x + dx / len * push, o.y + dy / len * push)
                val left = if (dx < 0) q.x - m.size.width else q.x
                drawText(m, topLeft = Offset(left.coerceIn(0f, size.width - m.size.width), (q.y - m.size.height / 2).coerceIn(0f, size.height - m.size.height)))
            }
        }
        if (r.polaris.altitude > 0) {
            val o = at(r.polaris.azimuth, r.polaris.altitude)
            drawCircle(accent, 5.dp.toPx(), o, style = Stroke(2.dp.toPx()))
            drawCircle(star, 2.5.dp.toPx(), o)
            val m = text.measure("Polaris", small)
            drawText(m, topLeft = Offset(o.x + 8, o.y + 2))
        }
        if (r.moon.dot.altitude > 0) {
            val o = at(r.moon.dot.azimuth, r.moon.dot.altitude)
            drawCircle(moonColor.copy(alpha = (0.35 + 0.65 * r.moon.phase.illuminated).toFloat()), 7.dp.toPx(), o)
            val m = text.measure("Moon", small)
            drawText(m, topLeft = Offset(o.x + 10, o.y - m.size.height / 2))
        }
        if (r.sun.altitude > 0) drawCircle(Color(0xFFFFC94D), 8.dp.toPx(), at(r.sun.azimuth, r.sun.altitude))
    }
}
