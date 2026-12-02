package com.bastion.terminal.nav

import java.time.Instant
import java.time.ZoneId
import java.time.format.DateTimeFormatter
import kotlin.math.atan2
import kotlin.math.cos
import kotlin.math.roundToInt
import kotlin.math.sin
import kotlin.math.sqrt

/**
 * What the Sky tool shows, built from [Sky] for one moment and place: plain lines plus the points to draw. Pure JVM
 * (SkyReportTest). Every number is computed; the text adds only fixed wording and what the tool cannot know.
 */
object SkyReport {
    data class Dot(val name: String, val azimuth: Double, val altitude: Double, val mag: Double)
    data class Pattern(val name: String, val dots: List<Dot>, val lines: List<Pair<Int, Int>>)
    data class Moon(val dot: Dot, val phase: Sky.Phase)
    data class Report(val lines: List<String>, val patterns: List<Pattern>, val polaris: Dot, val moon: Moon, val sun: Dot,
                      val southern: Boolean)

    /** Said under every sky report: what it is computed from and what it cannot know. */
    const val LIMITS = "Computed on this phone from your GPS position and the phone's clock, never by the AI. Bearings are " +
        "true (map north): a compass needs your area's declination (printed on USGS topo maps). A clock 4 minutes wrong " +
        "moves the sky about 1°. It does not know clouds, haze, terrain or trees on the horizon. Stars other than the pole " +
        "move about 15° an hour, so a bearing to one goes stale."

    private val HM = DateTimeFormatter.ofPattern("HH:mm")

    fun build(now: Long, lat: Double, lon: Double, zone: ZoneId): Report {
        val southern = lat < 0
        val polaris = dot(Sky.POLARIS, now, lat, lon)
        val patterns = Sky.FIGURES.map { f -> Pattern(f.name, f.stars.map { dot(it, now, lat, lon) }, f.lines) }
        val moonPlace = Sky.moonPlace(now, lat, lon)
        val phase = Sky.moonPhase(now)
        val moon = Moon(Dot("Moon", moonPlace.azimuth, moonPlace.altitude, -10.0), phase)
        val sunPos = com.bastion.terminal.map.Sun.position(now, lat, lon)
        val sun = Dot("Sun", sunPos.azimuth, sunPos.elevation, -26.0)

        // Not LocalDate.ofInstant: that needs Android 14 (lint NewApi); this works from Android 8.
        val dayStart = Instant.ofEpochMilli(now).atZone(zone).toLocalDate().atStartOfDay(zone).toInstant().toEpochMilli()
        fun times(threshold: Double, alt: (Long) -> Double) = Sky.crossings(dayStart, 86_400_000L, threshold, altitude = alt)
        fun hm(t: Long) = HM.format(Instant.ofEpochMilli(t).atZone(zone))
        val sunAlt = { t: Long -> Sky.sunAltitude(t, lat, lon) }

        val lines = ArrayList<String>()
        lines += when {
            !southern -> "North star (Polaris): ${bearing(polaris.azimuth)}, ${up(polaris.altitude)}." +
                if (polaris.altitude < 5) " It is very low here and hard to see." else ""
            else -> "No bright star marks south. The south celestial pole is 180° true, ${up(Sky.poleAltitude(lat))}."
        }
        val wanted = if (southern) listOf("Southern Cross", "Pointers", "Orion's Belt") else listOf("Big Dipper", "Cassiopeia", "Orion's Belt")
        for (p in patterns.filter { it.name in wanted }) lines += "${p.name}: ${where(p)}."
        lines += "Moon: ${phase.name.lowercase()}, ${(phase.illuminated * 100).roundToInt()}% lit, " +
            (if (moon.dot.altitude > 0) "${bearing(moon.dot.azimuth)}, ${up(moon.dot.altitude)}" else "below the horizon") + ". " +
            riseSet("Moonrise", "moonset", times(Sky.MOONRISE) { Sky.moonPlace(it, lat, lon).altitude }, ::hm)
        lines += riseSet("Sunrise", "sunset", times(Sky.SUNRISE, sunAlt), ::hm)
        lines += "Twilight begins / ends: " + listOf("civil" to Sky.CIVIL, "nautical" to Sky.NAUTICAL, "astronomical" to Sky.ASTRONOMICAL)
            .joinToString("; ") { (name, h) -> "$name ${span(times(h, sunAlt), ::hm)}" } + "."
        lines += when {
            sun.altitude > Sky.SUNRISE -> "Daylight: stars cannot be seen now; the chart shows where they are."
            sun.altitude > Sky.CIVIL -> "Civil twilight: only the brightest stars show."
            sun.altitude > Sky.ASTRONOMICAL -> "Twilight: stars are coming out."
            else -> "Night."
        }
        return Report(lines, patterns, polaris, moon, sun, southern)
    }

    private fun dot(s: Sky.Star, now: Long, lat: Double, lon: Double) = Sky.place(s, now, lat, lon).let { Dot(s.name, it.azimuth, it.altitude, s.mag) }

    fun bearing(az: Double): String {
        val b = az.roundToInt().mod(360)
        return "$b° true (${Nav.compass(b)})"
    }

    fun up(alt: Double): String = "${alt.roundToInt()}° up"

    /** Where a pattern is: the direction of its middle, or below the horizon. */
    fun where(p: Pattern): String {
        val above = p.dots.count { it.altitude > 0 }
        if (above == 0) return "below the horizon now"
        // Mean direction of the stars (unit vectors), so a pattern across north does not average to south.
        var x = 0.0; var y = 0.0; var z = 0.0
        for (d in p.dots) {
            val a = Math.toRadians(d.azimuth); val h = Math.toRadians(d.altitude)
            x += cos(h) * sin(a); y += cos(h) * cos(a); z += sin(h)
        }
        val az = Math.toDegrees(atan2(x, y)).mod(360.0)
        val alt = Math.toDegrees(atan2(z, sqrt(x * x + y * y)))
        return "${bearing(az)}, ${up(alt)}" + if (above < p.dots.size) ", partly below the horizon" else ""
    }

    private fun riseSet(rise: String, set: String, x: List<Sky.Crossing>, hm: (Long) -> String): String {
        val r = x.firstOrNull { it.rising }
        val s = x.firstOrNull { !it.rising }
        return when {
            r == null && s == null -> "No $rise or $set today."
            else -> listOf(r?.let { "$rise ${hm(it.epochMillis)}" } ?: "no ${rise.lowercase()} today",
                s?.let { "$set ${hm(it.epochMillis)}" } ?: "no $set today").joinToString(", ") + "."
        }.replaceFirstChar { it.uppercase() }
    }

    private fun span(x: List<Sky.Crossing>, hm: (Long) -> String): String {
        val begin = x.firstOrNull { it.rising }
        val end = x.firstOrNull { !it.rising }
        return when {
            begin != null && end != null -> "${hm(begin.epochMillis)} / ${hm(end.epochMillis)}"
            begin != null -> "${hm(begin.epochMillis)} / does not end today"
            end != null -> "already begun / ${hm(end.epochMillis)}"
            else -> "none today"
        }
    }
}
