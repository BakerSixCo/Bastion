package com.bastion.terminal.link

import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale
import java.util.TimeZone

/** Friend, hostile and so on, from the CoT type's second letter (MIL-STD-2525 affiliation); POINT for map points. */
enum class Affiliation(val label: String) {
    FRIEND("friendly"), HOSTILE("hostile"), SUSPECT("suspect"), NEUTRAL("neutral"), UNKNOWN("unknown"),
    PENDING("pending"), POINT("point");

    companion object {
        fun of(type: String): Affiliation {
            if (!type.startsWith("a-")) return POINT
            return when (type.getOrNull(2)) {
                'f', 'a' -> FRIEND
                'h', 'j', 'k' -> HOSTILE
                's' -> SUSPECT
                'n' -> NEUTRAL
                'p' -> PENDING
                else -> UNKNOWN
            }
        }
    }
}

/** A unit / contact / marker on the TAK picture. */
data class TakContact(
    val uid: String,
    val callsign: String,
    val type: String,
    val lat: Double,
    val lon: Double,
    val battery: Int?,
    val team: String?,
    val role: String?,
    val seenAt: Long,
    /** When the sender said this report goes stale (CoT `stale`); null when not given. */
    val staleAt: Long? = null,
    /** The marker's own notes (CoT `remarks`), shown as data. */
    val remarks: String? = null,
    /** Horizontal accuracy in metres (CoT `ce`), when the sender gave a real one. */
    val accuracyM: Double? = null,
) {
    val hasPosition: Boolean get() = !(lat == 0.0 && lon == 0.0)
    val isMeshNode: Boolean get() = uid.startsWith("MESHTASTIC-")
    val affiliation: Affiliation get() = Affiliation.of(type)
    fun isStale(now: Long): Boolean = staleAt != null && now > staleAt
}

data class TakChat(val sender: String, val text: String, val room: String, val time: Long)

/** ATAK's team alerts (Meshtastic's ATAK definitions name the same CoT types). */
enum class AlertKind(val label: String) {
    EMERGENCY_911("911 alert"), RING_THE_BELL("Ring the bell"), IN_CONTACT("Troops in contact"),
    GEOFENCE("Geofence breached"), CUSTOM("Alert");

    companion object {
        fun of(type: String): AlertKind? = when (type) {
            "b-a-o-tbl" -> EMERGENCY_911
            "b-a-o-pan" -> RING_THE_BELL
            "b-a-o-opn" -> IN_CONTACT
            "b-a-g" -> GEOFENCE
            "b-a-o-c" -> CUSTOM
            else -> null
        }
    }
}

data class TakAlert(
    val uid: String,
    val kind: AlertKind,
    val sender: String,
    /** The sender's TAK uid (CoT link), so a cancel from them clears it. */
    val senderUid: String?,
    val lat: Double?,
    val lon: Double?,
    val time: Long,
    val staleAt: Long?,
)

enum class DrawingKind(val label: String) { ROUTE("route"), LINE("line"), AREA("area"), RECTANGLE("rectangle"), CIRCLE("circle"), RANGE_BEARING("range and bearing") }

/** A route or shape someone drew in TAK: shown on BASTION's map, edited in ATAK. */
data class TakDrawing(
    val uid: String,
    val name: String,
    val kind: DrawingKind,
    /** (lat, lon) points; a circle has its centre only. */
    val points: List<Pair<Double, Double>>,
    val radiusM: Double? = null,
    /** ARGB colour the drawer chose, when given. */
    val color: Int? = null,
    val remarks: String? = null,
    val seenAt: Long,
    val staleAt: Long? = null,
)

/** A CASEVAC / MEDEVAC (9-line) request: shown as sent, never acted on by BASTION. */
data class TakCasevac(
    val uid: String,
    val title: String,
    val lat: Double?,
    val lon: Double?,
    /** (label, value) pairs in the order the request gave them. */
    val fields: List<Pair<String, String>>,
    val time: Long,
    val staleAt: Long?,
)

/**
 * Cursor-on-Target (CoT) XML reading and writing — the format TAK uses. Pure JVM (CotTest). Everything parsed here is
 * **data from the network picture**: displayed, never executed or obeyed, and never sent on by BASTION.
 */
object Cot {
    sealed class Event {
        data class Contact(val contact: TakContact) : Event()
        data class Chat(val chat: TakChat) : Event()
        data class Alert(val alert: TakAlert) : Event()
        /** An alert was cancelled: [uid] is the alert event's uid, [senderUid] its sender's. */
        data class AlertCancel(val uid: String, val senderUid: String?) : Event()
        data class Drawing(val drawing: TakDrawing) : Event()
        data class Casevac(val casevac: TakCasevac) : Event()
        /** A marker, route or shape was deleted by its owner (CoT t-x-d-d). */
        data class Delete(val uid: String) : Event()
        /** Keep-alives, protocol negotiation, anything BASTION doesn't show. */
        data object Other : Event()
    }

    private const val MAX_POINTS = 500
    private const val NO_ACCURACY = 9_999_999.0

    private fun attr(xml: String, tag: String, name: String): String? {
        val t = Regex("<$tag\\b[^>]*>").find(xml)?.value ?: return null
        return attrIn(t, name)
    }

    private fun attrIn(element: String, name: String): String? =
        Regex("\\b$name\\s*=\\s*(['\"])(.*?)\\1").find(element)?.groupValues?.get(2)?.let(::unescape)

    private fun unescape(s: String) = s.replace("&lt;", "<").replace("&gt;", ">").replace("&quot;", "\"")
        .replace("&apos;", "'").replace("&amp;", "&")

    fun escape(s: String) = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        .replace("\"", "&quot;").replace("'", "&apos;")

    /** CoT time ("2026-12-01T20:00:00.000Z"); null when missing or malformed. */
    fun time(s: String?): Long? = s?.let { runCatching { java.time.Instant.parse(it.trim()).toEpochMilli() }.getOrNull() }

    private fun remarks(xml: String): String? =
        Regex("(?s)<remarks\\b[^>]*>(.*?)</remarks>").find(xml)?.groupValues?.get(1)?.let(::unescape)?.trim()?.takeIf { it.isNotEmpty() }?.take(2000)

    private fun point(xml: String): Pair<Double, Double>? {
        val lat = attr(xml, "point", "lat")?.toDoubleOrNull() ?: return null
        val lon = attr(xml, "point", "lon")?.toDoubleOrNull() ?: return null
        if (lat !in -90.0..90.0 || lon !in -180.0..180.0) return null
        return lat to lon
    }

    /** "lat,lon[,hae]" from a link's point attribute. */
    private fun linkPoint(s: String?): Pair<Double, Double>? {
        val parts = s?.split(',') ?: return null
        val lat = parts.getOrNull(0)?.trim()?.toDoubleOrNull() ?: return null
        val lon = parts.getOrNull(1)?.trim()?.toDoubleOrNull() ?: return null
        return if (lat in -90.0..90.0 && lon in -180.0..180.0) lat to lon else null
    }

    private fun links(xml: String): List<String> = Regex("<link\\b[^>]*>").findAll(xml).map { it.value }.toList()

    private fun name(xml: String, fallback: String) = (attr(xml, "contact", "callsign") ?: fallback).take(80)

    fun parse(xml: String, now: Long = System.currentTimeMillis()): Event {
        val type = attr(xml, "event", "type") ?: return Event.Other
        val uid = attr(xml, "event", "uid")?.take(120) ?: return Event.Other
        val stale = time(attr(xml, "event", "stale"))
        return when {
            // Control traffic: pings, pongs, protocol support; deletes are the one tasking BASTION honours.
            type == "t-x-d-d" -> links(xml).firstNotNullOfOrNull { attrIn(it, "uid") }?.take(120)?.let { Event.Delete(it) } ?: Event.Other
            type.startsWith("t-") -> Event.Other
            type == "b-t-f" -> {
                val text = remarks(xml)
                if (text.isNullOrEmpty()) Event.Other
                else Event.Chat(
                    TakChat(
                        sender = attr(xml, "__chat", "senderCallsign") ?: "Unknown",
                        text = text,
                        room = attr(xml, "__chat", "chatroom") ?: "",
                        time = now,
                    )
                )
            }
            type == "b-a-o-can" -> Event.AlertCancel(uid, links(xml).firstNotNullOfOrNull { attrIn(it, "uid") })
            AlertKind.of(type) != null -> {
                val p = point(xml)
                val sender = Regex("(?s)<emergency\\b[^>]*>(.*?)</emergency>").find(xml)?.groupValues?.get(1)?.let(::unescape)?.trim()
                    ?.takeIf { it.isNotEmpty() } ?: name(xml, uid).removeSuffix("-Alert")
                if (attr(xml, "emergency", "cancel") == "true") Event.AlertCancel(uid, links(xml).firstNotNullOfOrNull { attrIn(it, "uid") })
                else Event.Alert(
                    TakAlert(uid, AlertKind.of(type)!!, sender.take(80), links(xml).firstNotNullOfOrNull { attrIn(it, "uid") }?.take(120),
                        p?.first, p?.second, now, stale)
                )
            }
            type == "b-r-f-h-c" -> {
                val p = point(xml)
                val med = Regex("<_medevac_\\b[^>]*>").find(xml)?.value.orEmpty()
                val order = CASEVAC_LABELS.keys.toList()
                val raw = Regex("\\s([A-Za-z_][A-Za-z0-9_]*)\\s*=\\s*(['\"])(.*?)\\2").findAll(med)
                    .map { it.groupValues[1] to unescape(it.groupValues[3]).trim() }.toList()
                val sloped = raw.any { (k, v) -> k == "terrain_slope" && v == "true" }
                val fields = raw.asSequence()
                    .filter { (k, _) -> sloped || k != "terrain_slope_dir" }
                    .mapNotNull { (k, v) -> casevacValue(k, v)?.let { k to it } }
                    .sortedBy { (k, _) -> order.indexOf(k).let { if (it < 0) Int.MAX_VALUE else it } }
                    .map { (k, v) -> (CASEVAC_LABELS[k] ?: k.replace('_', ' ')) to v }
                    .take(40).toList() + zmist(xml) + listOfNotNull(remarks(xml)?.let { "remarks" to it.take(500) })
                Event.Casevac(TakCasevac(uid, (attrIn(med, "title") ?: name(xml, "CASEVAC")).take(80), p?.first, p?.second, fields, now, stale))
            }
            type == "b-m-r" -> {
                val pts = links(xml).mapNotNull { linkPoint(attrIn(it, "point")) }.take(MAX_POINTS)
                if (pts.size < 2) Event.Other
                else Event.Drawing(TakDrawing(uid, name(xml, "Route"), DrawingKind.ROUTE, pts, color = color(xml), remarks = remarks(xml), seenAt = now, staleAt = stale))
            }
            // ATAK writes a shape's corners as <link point="lat,lon,hae"/>; other TAK clients use <polyline closed><vertex/>.
            type == "u-d-f" || type == "u-d-f-m" || type == "u-d-r" -> {
                val linked = links(xml).mapNotNull { linkPoint(attrIn(it, "point")) }
                val vertices = Regex("<vertex\\b[^>]*>").findAll(xml).mapNotNull { v ->
                    val lat = attrIn(v.value, "lat")?.toDoubleOrNull(); val lon = attrIn(v.value, "lon")?.toDoubleOrNull()
                    if (lat != null && lon != null && lat in -90.0..90.0 && lon in -180.0..180.0) lat to lon else null
                }.toList()
                val pts = (linked.ifEmpty { vertices }).take(MAX_POINTS)
                if (pts.size < 2) return Event.Other
                val closedAttr = attr(xml, "polyline", "closed")
                val kind = when {
                    type == "u-d-r" -> DrawingKind.RECTANGLE
                    pts.size > 2 && pts.first() == pts.last() -> DrawingKind.AREA
                    closedAttr == "true" || closedAttr == "1" -> DrawingKind.AREA
                    else -> DrawingKind.LINE
                }
                Event.Drawing(TakDrawing(uid, name(xml, "Shape"), kind, pts, color = color(xml), remarks = remarks(xml), seenAt = now, staleAt = stale))
            }
            // ATAK's DrawingCircle writes the radius as ellipse major (and minor); ellipses (u-d-c-e) store axes
            // differently, so they are left to ATAK.
            type == "u-d-c-c" -> {
                val c = point(xml) ?: return Event.Other
                val r = attr(xml, "ellipse", "major")?.toDoubleOrNull()?.takeIf { it > 0 && it < 1_000_000 } ?: return Event.Other
                Event.Drawing(TakDrawing(uid, name(xml, "Circle"), DrawingKind.CIRCLE, listOf(c), r, color(xml), remarks(xml), now, stale))
            }
            // ATAK's RangeAndBearingMapItem.toCot: point = start, range in metres and bearing in degrees true
            // (GeoCalculations.distanceTo / bearingTo); bearingUnits and northRef are only the sender's display choice.
            type == "u-rb-a" -> {
                val a = point(xml) ?: return Event.Other
                val range = attr(xml, "range", "value")?.toDoubleOrNull()?.takeIf { it > 0 && it < 20_000_000 } ?: return Event.Other
                val bearing = attr(xml, "bearing", "value")?.toDoubleOrNull() ?: return Event.Other
                Event.Drawing(TakDrawing(uid, name(xml, "Range and bearing"), DrawingKind.RANGE_BEARING,
                    listOf(a, destination(a.first, a.second, bearing, range)), color = color(xml), remarks = remarks(xml), seenAt = now, staleAt = stale))
            }
            // a-* = people/units; b-m-p-* = map points/markers; u-d-p = a drawn point.
            type.startsWith("a-") || type.startsWith("b-m-p") || type == "u-d-p" -> {
                val (lat, lon) = point(xml) ?: return Event.Other
                Event.Contact(
                    TakContact(
                        uid = uid,
                        callsign = name(xml, uid),
                        type = type,
                        lat = lat,
                        lon = lon,
                        battery = attr(xml, "status", "battery")?.toIntOrNull()?.takeIf { it in 0..100 },
                        team = attr(xml, "__group", "name"),
                        role = attr(xml, "__group", "role"),
                        seenAt = now,
                        staleAt = stale,
                        remarks = remarks(xml),
                        accuracyM = attr(xml, "point", "ce")?.toDoubleOrNull()?.takeIf { it > 0 && it < NO_ACCURACY },
                    )
                )
            }
            else -> Event.Other
        }
    }

    /** ATAK's colour attributes are signed ARGB integers. */
    private fun color(xml: String): Int? = (attr(xml, "strokeColor", "value") ?: attr(xml, "link_attr", "color")
        ?: attr(xml, "color", "argb") ?: attr(xml, "color", "value"))?.toLongOrNull()?.toInt()

    /**
     * 9-line attribute names, in line order, with plain labels: ATAK's (ATAK-CIV `MedLineView`) and the spellings
     * Meshtastic's TAKPacket-SDK `CotXmlBuilder` writes when it rebuilds a CASEVAC that crossed the mesh (`none`,
     * `non_us_*`, the HLZ brief). Any other attribute is shown with its own name after these.
     */
    val CASEVAC_LABELS = linkedMapOf(
        "freq" to "Line 2 radio frequency", "precedence" to "Line 3 precedence",
        "urgent" to "Line 3 urgent patients", "urgent_surgical" to "Line 3 urgent surgical patients",
        "priority" to "Line 3 priority patients", "routine" to "Line 3 routine patients", "convenience" to "Line 3 convenience patients",
        "equipment_none" to "Line 4 no special equipment", "none" to "Line 4 no special equipment", "hoist" to "Line 4 hoist",
        "extraction_equipment" to "Line 4 extraction equipment", "ventilator" to "Line 4 ventilator", "blood" to "Line 4 blood",
        "equipment_other" to "Line 4 other equipment", "equipment_detail" to "Line 4 equipment detail",
        "litter" to "Line 5 litter patients", "ambulatory" to "Line 5 ambulatory patients",
        "security" to "Line 6 security at pickup site", "hlz_marking" to "Line 7 pickup site marking",
        "hlz_other" to "Line 7 marking detail", "zone_prot_marker" to "Line 7 marker",
        "us_military" to "Line 8 US military", "us_civilian" to "Line 8 US civilian",
        "nonus_military" to "Line 8 non-US military", "non_us_military" to "Line 8 non-US military",
        "nonus_civilian" to "Line 8 non-US civilian", "non_us_civilian" to "Line 8 non-US civilian",
        "epw" to "Line 8 EPW", "child" to "Line 8 children",
        "terrain_none" to "Line 9 terrain: none", "terrain_slope" to "Line 9 terrain: slope",
        "terrain_slope_dir" to "Line 9 slope direction", "terrain_rough" to "Line 9 terrain: rough",
        "terrain_loose" to "Line 9 terrain: loose", "terrain_trees" to "Line 9 terrain: trees",
        "terrain_wires" to "Line 9 terrain: wires", "terrain_other" to "Line 9 terrain: other",
        "terrain_other_detail" to "Line 9 terrain detail",
        "zone_protected_coord" to "HLZ brief: protected coordinate", "marked_by" to "HLZ brief: marked by",
        "obstacles" to "HLZ brief: obstacles", "winds_are_from" to "HLZ brief: winds from",
        "friendlies" to "HLZ brief: friendlies", "enemy" to "HLZ brief: enemy", "hlz_remarks" to "HLZ brief: remarks",
        "medline_remarks" to "Remarks",
    )

    /**
     * Lines 6 and 7 (ATAK-CIV res/values/arrays.xml and strings.xml). ATAK's own form stores the list position
     * (MedLineView: `"" + getSelectedItemPosition()`); Meshtastic's SDK writes the letter or name (N/P/E/X;
     * Panels/Pyro/Smoke/None/Other). Both are read here; anything else is shown as sent.
     */
    private val SECURITY = listOf("N - No enemy troops in area", "P - Possible enemy troops in area",
        "E - Enemy troops, approach with caution", "X - Enemy troops, armed escort required")
    private val SECURITY_NAMES = mapOf("N" to 0, "NO ENEMY" to 0, "P" to 1, "POSSIBLE ENEMY" to 1,
        "E" to 2, "ENEMY IN AREA" to 2, "X" to 3, "ENEMY IN ARMED CONTACT" to 3)
    private val HLZ_MARKING = listOf("A - Panels", "B - Pyrotechnic signal", "C - Smoke", "D - None", "E - Other")
    private val HLZ_NAMES = mapOf("PANELS" to 0, "PYRO" to 1, "PYROTECHNIC" to 1, "PYROTECHNIC SIGNAL" to 1,
        "SMOKE" to 2, "NONE" to 3, "OTHER" to 4)

    private fun coded(v: String, list: List<String>, names: Map<String, Int>): String? =
        (v.toIntOrNull() ?: names[v.trim().uppercase(Locale.ROOT)])?.let { list.getOrNull(it) } ?: v.take(80).ifEmpty { null }

    /** The value to show, or null to leave the attribute out (blank, unticked, zero patients, internal). */
    private fun casevacValue(key: String, v: String): String? = when {
        key == "title" || key == "uid" -> null
        key == "security" -> coded(v, SECURITY, SECURITY_NAMES)
        key == "hlz_marking" -> coded(v, HLZ_MARKING, HLZ_NAMES)
        // ATAK writes freq="0.0" when no frequency was entered (measured, ATAK 5.5.1.8).
        key == "freq" && v.toDoubleOrNull() == 0.0 -> null
        v.isEmpty() || v == "false" || v == "0" -> null
        v == "true" -> "yes"
        else -> v.take(200)
    }

    /**
     * ZMIST lines (one per patient: zap number, mechanism of injury, injuries, signs, treatment), as ATAK's MedLine
     * and Meshtastic's SDK write them: `<zMistsMap><zMist title z m i s t/></zMistsMap>`.
     */
    private fun zmist(xml: String): List<Pair<String, String>> =
        Regex("<zMist\\b[^>]*>").findAll(xml).take(10).mapIndexedNotNull { n, m ->
            val e = m.value
            val parts = listOf("z" to "zap number", "m" to "mechanism", "i" to "injuries", "s" to "signs", "t" to "treatment")
                .mapNotNull { (a, label) -> attrIn(e, a)?.trim()?.takeIf { it.isNotEmpty() }?.let { "$label ${it.take(200)}" } }
            if (parts.isEmpty()) null
            else ("ZMIST " + (attrIn(e, "title")?.trim()?.takeIf { it.isNotEmpty() }?.take(40) ?: "patient ${n + 1}")) to parts.joinToString("; ")
        }.toList()

    /** The point [meters] away from (lat, lon) on [bearingDeg] true (spherical earth; good to metres at TAK ranges). */
    fun destination(lat: Double, lon: Double, bearingDeg: Double, meters: Double): Pair<Double, Double> {
        val r = 6_371_000.0
        val d = meters / r
        val b = Math.toRadians(bearingDeg)
        val p1 = Math.toRadians(lat)
        val l1 = Math.toRadians(lon)
        val p2 = Math.asin(Math.sin(p1) * Math.cos(d) + Math.cos(p1) * Math.sin(d) * Math.cos(b))
        val l2 = l1 + Math.atan2(Math.sin(b) * Math.sin(d) * Math.cos(p1), Math.cos(d) - Math.sin(p1) * Math.sin(p2))
        return Math.toDegrees(p2) to ((Math.toDegrees(l2) + 540) % 360 - 180)
    }

    private fun iso(t: Long) = SimpleDateFormat("yyyy-MM-dd'T'HH:mm:ss'Z'", Locale.US)
        .apply { timeZone = TimeZone.getTimeZone("UTC") }.format(Date(t))

    /** A GeoChat message to "All Chat Rooms" from BASTION ([senderUid] is this install's id). */
    fun chat(senderUid: String, callsign: String, text: String, now: Long = System.currentTimeMillis()): String {
        val id = java.util.UUID.randomUUID().toString()
        val t = iso(now)
        val stale = iso(now + 24 * 3600_000L)
        val u = escape(senderUid)
        val c = escape(callsign)
        return "<event version=\"2.0\" uid=\"GeoChat.$u.All Chat Rooms.$id\" type=\"b-t-f\" time=\"$t\" start=\"$t\" " +
            "stale=\"$stale\" how=\"h-g-i-g-o\"><point lat=\"0\" lon=\"0\" hae=\"9999999.0\" ce=\"9999999.0\" le=\"9999999.0\"/>" +
            "<detail><__chat parent=\"RootContactGroup\" groupOwner=\"false\" messageId=\"$id\" chatroom=\"All Chat Rooms\" " +
            "id=\"All Chat Rooms\" senderCallsign=\"$c\"><chatgrp uid0=\"$u\" uid1=\"All Chat Rooms\" id=\"All Chat Rooms\"/></__chat>" +
            "<link uid=\"$u\" type=\"a-f-G-U-C\" relation=\"p-p\"/>" +
            "<remarks source=\"BAO.F.ATAK.$u\" to=\"All Chat Rooms\" time=\"$t\">${escape(text)}</remarks></detail></event>"
    }

    /** Great-circle distance in metres. */
    fun distanceMeters(lat1: Double, lon1: Double, lat2: Double, lon2: Double): Double {
        val r = 6_371_000.0
        val dLat = Math.toRadians(lat2 - lat1)
        val dLon = Math.toRadians(lon2 - lon1)
        val a = Math.sin(dLat / 2).let { it * it } +
            Math.cos(Math.toRadians(lat1)) * Math.cos(Math.toRadians(lat2)) * Math.sin(dLon / 2).let { it * it }
        return 2 * r * Math.asin(Math.sqrt(a))
    }
}
