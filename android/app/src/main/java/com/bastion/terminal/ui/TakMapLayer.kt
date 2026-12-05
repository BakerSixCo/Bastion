package com.bastion.terminal.ui

import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.PathEffect
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.text.TextMeasurer
import com.bastion.terminal.link.Affiliation
import com.bastion.terminal.link.AlertState
import com.bastion.terminal.link.CasevacState
import com.bastion.terminal.link.DrawingKind
import com.bastion.terminal.link.TakContact
import com.bastion.terminal.link.TakDrawing

/** Colours for the TAK picture: the standard affiliation fills (MIL-STD-2525: friend blue, hostile red...). Pure. */
object TakMapStyle {
    fun affiliation(a: Affiliation): Long = when (a) {
        Affiliation.FRIEND -> 0xFF80E0FF
        Affiliation.HOSTILE, Affiliation.SUSPECT -> 0xFFFF8080
        Affiliation.NEUTRAL -> 0xFFAAFFAA
        Affiliation.UNKNOWN, Affiliation.PENDING -> 0xFFFFFF80
        Affiliation.POINT -> 0xFFEF6C00
    }

    /** The drawer's colour, made opaque enough to see; a default blue when none was sent. */
    fun drawing(argb: Int?): Long = if (argb == null) 0xFF1565C0 else (argb.toLong() and 0xFFFFFF) or 0xFF000000

    /** Label for a unit or marker: its name, its type when not friendly, and its age once stale. */
    fun label(c: TakContact, now: Long): String {
        val name = c.callsign.substringBefore(" - ")
        val kind = if (c.affiliation == Affiliation.FRIEND || c.affiliation == Affiliation.POINT) "" else " (${c.affiliation.label})"
        val stale = if (c.isStale(now)) " · " + com.bastion.terminal.nav.Nav.ageText(c.seenAt, now) else ""
        return name + kind + stale
    }
}

/**
 * Draws what TAK shares on BASTION's map, read-only (owner 12-01): routes and shapes as their sender drew them (dashed
 * once past their stale time), units and markers in their affiliation colour (faded and aged once stale), and team
 * alerts and CASEVAC pickup sites as red markers. Editing happens in ATAK; going somewhere uses BASTION's own routes.
 */
internal fun DrawScope.drawTakPicture(
    text: TextMeasurer, density: Float, zoom: Double, now: Long, metersPerPixel: Double,
    contacts: List<TakContact>, drawings: List<TakDrawing>, alerts: List<AlertState>, casevacs: List<CasevacState>,
    at: (Double, Double) -> Offset,
    marker: DrawScope.(Float, Float, Color, String) -> Unit,
    label: DrawScope.(String, Float, Float) -> Unit,
) {
    fun off(o: Offset, pad: Float = 50f) = o.x < -pad || o.y < -pad || o.x > size.width + pad || o.y > size.height + pad
    for (d in drawings) {
        val color = Color(TakMapStyle.drawing(d.color))
        val old = d.staleAt != null && now > d.staleAt
        val dash = if (old) PathEffect.dashPathEffect(floatArrayOf(8f * density, 6f * density)) else null
        if (d.kind == DrawingKind.CIRCLE) {
            val c = at(d.points[0].first, d.points[0].second)
            val r = ((d.radiusM ?: 0.0) / metersPerPixel).toFloat()
            if (r < 2f || off(c, r + 50f)) continue
            drawCircle(color.copy(alpha = 0.15f), r, c)
            drawCircle(color, r, c, style = Stroke(2.5f * density, pathEffect = dash))
            if (zoom >= 10.5) label(d.name, c.x + 6 * density, c.y - r - 18 * density)
            continue
        }
        val pts = d.points.map { at(it.first, it.second) }
        if (pts.all { off(it, 200f) }) continue
        val closed = d.kind == DrawingKind.AREA || d.kind == DrawingKind.RECTANGLE
        val p = Path().apply {
            pts.forEachIndexed { i, o -> if (i == 0) moveTo(o.x, o.y) else lineTo(o.x, o.y) }
            if (closed) close()
        }
        if (closed) drawPath(p, color.copy(alpha = 0.15f))
        drawPath(p, Color.White, style = Stroke(5f * density, pathEffect = dash))
        drawPath(p, color, style = Stroke(3f * density, pathEffect = dash))
        if (d.kind == DrawingKind.ROUTE) pts.forEachIndexed { i, o -> if (i > 0 && i < pts.size - 1) drawCircle(color, 4f * density, o) }
        if (zoom >= 10.5) label(d.name + (if (old) " (old)" else ""), pts[0].x + 8 * density, pts[0].y - 22 * density)
    }
    for (c in contacts) {
        if (!c.hasPosition) continue
        val o = at(c.lat, c.lon)
        if (off(o)) continue
        val stale = c.isStale(now)
        val fill = Color(TakMapStyle.affiliation(c.affiliation)).let { if (stale) it.copy(alpha = 0.45f) else it }
        val ring = if (stale) Color(0x99FFFFFF) else Color.White
        if (c.affiliation == Affiliation.HOSTILE || c.affiliation == Affiliation.SUSPECT) {
            // The hostile frame is a diamond.
            val r = 9f * density
            val p = Path().apply { moveTo(o.x, o.y - r); lineTo(o.x + r, o.y); lineTo(o.x, o.y + r); lineTo(o.x - r, o.y); close() }
            drawPath(p, fill)
            drawPath(p, Color(0xFF7F0000), style = Stroke(1.5f * density))
        } else {
            drawCircle(ring, 8f * density, o)
            drawCircle(fill, 6f * density, o)
        }
        label(TakMapStyle.label(c, now), o.x + 10 * density, o.y - 8 * density)
    }
    for (c in casevacs) {
        val la = c.casevac.lat ?: continue
        val lo = c.casevac.lon ?: continue
        val o = at(la, lo)
        if (off(o)) continue
        marker(o.x, o.y, EmergencyRed, "+")
        label("CASEVAC " + c.casevac.title, o.x + 12 * density, o.y - 8 * density)
    }
    for (a in alerts) {
        val la = a.alert.lat ?: continue
        val lo = a.alert.lon ?: continue
        val o = at(la, lo)
        if (off(o)) continue
        drawCircle(EmergencyRed.copy(alpha = 0.25f), 20f * density, o)
        marker(o.x, o.y, EmergencyRed, "!")
        label(a.alert.kind.label + ": " + a.alert.sender, o.x + 12 * density, o.y - 8 * density)
    }
}
