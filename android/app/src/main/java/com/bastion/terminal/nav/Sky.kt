package com.bastion.terminal.nav

import com.bastion.terminal.map.Sun
import kotlin.math.abs
import kotlin.math.asin
import kotlin.math.atan2
import kotlin.math.cos
import kotlin.math.sin
import kotlin.math.tan

/**
 * The night sky, computed on the phone from the GPS position and the clock (owner 12-01: "Yes" to a Sky tool).
 * Never produced by the AI model (CLAUDE.md: every position, bearing and time BASTION states is computed).
 *
 * Methods, all standard and pure JVM (SkyTest checks them against Meeus' worked examples and US Naval Observatory
 * data): sidereal time and precession from Meeus, *Astronomical Algorithms* (2nd ed., ch. 12 and 21); the moon from
 * the Astronomical Almanac's low-precision formulas (about 0.3° in longitude, 0.2° in latitude); the sun from [Sun];
 * star positions from SIMBAD (ICRS, J2000), precessed to the date. Nutation and aberration (under 1') are left out.
 *
 * Bearings are **true** (map north). A magnetic compass needs the local declination, which BASTION does not compute.
 */
object Sky {
    const val J2000 = 2451545.0

    /** Julian day of an instant. */
    fun jd(epochMillis: Long): Double = epochMillis / 86_400_000.0 + 2440587.5

    /** Greenwich mean sidereal time in degrees (Meeus 12.4). */
    fun gmst(jd: Double): Double {
        val t = (jd - J2000) / 36525.0
        return (280.46061837 + 360.98564736629 * (jd - J2000) + 0.000387933 * t * t - t * t * t / 38_710_000.0).mod(360.0)
    }

    /** [azimuth] degrees from true north, clockwise; [altitude] degrees above the horizon (geometric, no refraction). */
    data class Place(val azimuth: Double, val altitude: Double)

    /** Right ascension and declination of date (degrees) to azimuth and altitude for an observer (east longitude +). */
    fun horizontal(ra: Double, dec: Double, jd: Double, lat: Double, lon: Double): Place {
        val h = rad((gmst(jd) + lon - ra).mod(360.0))
        val phi = rad(lat)
        val d = rad(dec)
        val alt = asin(sin(phi) * sin(d) + cos(phi) * cos(d) * cos(h))
        val az = atan2(-sin(h) * cos(d), sin(d) * cos(phi) - cos(d) * sin(phi) * cos(h))
        return Place(deg(az).mod(360.0), deg(alt))
    }

    /** J2000 right ascension and declination precessed to [jd] (Meeus 21.2 and 21.4), degrees. */
    fun precess(ra0: Double, dec0: Double, jd: Double): Pair<Double, Double> {
        val t = (jd - J2000) / 36525.0
        val zeta = rad((2306.2181 * t + 0.30188 * t * t + 0.017998 * t * t * t) / 3600.0)
        val z = rad((2306.2181 * t + 1.09468 * t * t + 0.018203 * t * t * t) / 3600.0)
        val theta = rad((2004.3109 * t - 0.42665 * t * t - 0.041833 * t * t * t) / 3600.0)
        val a0 = rad(ra0)
        val d0 = rad(dec0)
        val a = cos(d0) * sin(a0 + zeta)
        val b = cos(theta) * cos(d0) * cos(a0 + zeta) - sin(theta) * sin(d0)
        val c = sin(theta) * cos(d0) * cos(a0 + zeta) + cos(theta) * sin(d0)
        val dec = if (abs(c) > 0.99) acosSafe(Math.hypot(a, b)) * (if (c < 0) -1 else 1) else asin(c)
        return Pair(deg(atan2(a, b) + z).mod(360.0), deg(dec))
    }

    /** A star BASTION draws: name, J2000 position (SIMBAD, ICRS) and visual magnitude. */
    data class Star(val name: String, val ra: Double, val dec: Double, val mag: Double)

    /** A star pattern used to find a direction, drawn as lines between its stars. */
    data class Figure(val name: String, val stars: List<Star>, val lines: List<Pair<Int, Int>>)

    // Coordinates from SIMBAD (simbad.harvard.edu mirror, 2026-12-01; query output SHA-256 ab845f86...cfc442).
    val POLARIS = Star("Polaris", 37.95456067, 89.26410897, 2.02)
    val BIG_DIPPER = Figure(
        "Big Dipper",
        listOf(
            Star("Dubhe", 165.93196467, 61.75103469, 1.79), Star("Merak", 165.46033230, 56.38243365, 2.37),
            Star("Phecda", 178.45769715, 53.69475973, 2.44), Star("Megrez", 183.85649936, 57.03261698, 3.32),
            Star("Alioth", 193.50728997, 55.95982296, 1.77), Star("Mizar", 200.98141867, 54.92535197, 2.23),
            Star("Alkaid", 206.88515734, 49.31326673, 1.86),
        ),
        listOf(0 to 1, 1 to 2, 2 to 3, 3 to 0, 3 to 4, 4 to 5, 5 to 6),
    )
    val CASSIOPEIA = Figure(
        "Cassiopeia",
        listOf(
            Star("Caph", 2.29452158, 59.14978110, 2.27), Star("Schedar", 10.12684601, 56.53732922, 2.23),
            Star("Navi", 14.17721289, 60.71674002, 2.39), Star("Ruchbah", 21.45396446, 60.23528403, 2.68),
            Star("Segin", 28.59889203, 63.67010007, 3.37),
        ),
        listOf(0 to 1, 1 to 2, 2 to 3, 3 to 4),
    )
    val SOUTHERN_CROSS = Figure(
        "Southern Cross",
        listOf(
            Star("Acrux", 186.64956340, -63.09909286, 0.76), Star("Mimosa", 191.93028656, -59.68877200, 1.25),
            Star("Gacrux", 187.79149838, -57.11321346, 1.64), Star("Imai", 183.78632700, -58.74892408, 2.75),
        ),
        listOf(0 to 2, 1 to 3),
    )
    val POINTERS = Figure(
        "Pointers",
        listOf(Star("Rigil Kentaurus", 219.90208, -60.83397, -0.1), Star("Hadar", 210.95585562, -60.37303516, 0.58)),
        listOf(0 to 1),
    )
    val ORION_BELT = Figure(
        "Orion's Belt",
        listOf(
            Star("Alnitak", 85.18969443, -1.94257359, 1.77), Star("Alnilam", 84.05338894, -1.20191914, 1.69),
            Star("Mintaka", 83.00166706, -0.29909511, 2.41),
        ),
        listOf(0 to 1, 1 to 2),
    )
    val FIGURES = listOf(BIG_DIPPER, CASSIOPEIA, SOUTHERN_CROSS, POINTERS, ORION_BELT)

    /** Where a star is now. */
    fun place(star: Star, epochMillis: Long, lat: Double, lon: Double): Place {
        val jd = jd(epochMillis)
        val (ra, dec) = precess(star.ra, star.dec, jd)
        return horizontal(ra, dec, jd, lat, lon)
    }

    /** The point due south of Polaris' circle: the true celestial pole's altitude equals the latitude. */
    fun poleAltitude(lat: Double): Double = abs(lat)

    // ---- Moon (Astronomical Almanac low-precision formulas) ----

    /** Geocentric ecliptic longitude and latitude (degrees) and horizontal parallax (degrees). */
    data class MoonEcliptic(val longitude: Double, val latitude: Double, val parallax: Double)

    fun moonEcliptic(jd: Double): MoonEcliptic {
        val t = (jd - J2000) / 36525.0
        fun s(a: Double, b: Double) = sin(rad(a + b * t))
        fun c(a: Double, b: Double) = cos(rad(a + b * t))
        val lon = 218.32 + 481267.881 * t + 6.29 * s(135.0, 477198.87) - 1.27 * s(259.3, -413335.36) +
            0.66 * s(235.7, 890534.22) + 0.21 * s(269.9, 954397.74) - 0.19 * s(357.5, 35999.05) - 0.11 * s(186.5, 966404.03)
        val lat = 5.13 * s(93.3, 483202.02) + 0.28 * s(228.2, 960400.89) - 0.28 * s(318.3, 6003.15) - 0.17 * s(217.6, -407332.21)
        val par = 0.9508 + 0.0518 * c(135.0, 477198.87) + 0.0095 * c(259.3, -413335.36) + 0.0078 * c(235.7, 890534.22) +
            0.0028 * c(269.9, 954397.74)
        return MoonEcliptic(lon.mod(360.0), lat, par)
    }

    private fun obliquity(jd: Double) = 23.439 - 0.0000004 * (jd - J2000)

    private fun eclipticToEquatorial(lonDeg: Double, latDeg: Double, jd: Double): Pair<Double, Double> {
        val e = rad(obliquity(jd))
        val l = rad(lonDeg)
        val b = rad(latDeg)
        val ra = atan2(sin(l) * cos(e) - tan(b) * sin(e), cos(l))
        val dec = asin(sin(b) * cos(e) + cos(b) * sin(e) * sin(l))
        return Pair(deg(ra).mod(360.0), deg(dec))
    }

    /** Where the moon's centre is for this observer (altitude corrected for parallax, about 1° near the horizon). */
    fun moonPlace(epochMillis: Long, lat: Double, lon: Double): Place {
        val jd = jd(epochMillis)
        val m = moonEcliptic(jd)
        val (ra, dec) = eclipticToEquatorial(m.longitude, m.latitude, jd)
        val geo = horizontal(ra, dec, jd, lat, lon)
        return Place(geo.azimuth, geo.altitude - m.parallax * cos(rad(geo.altitude)))
    }

    /** Sun's apparent ecliptic longitude (degrees), same formulas as [Sun]. */
    fun sunLongitude(jd: Double): Double {
        val d = jd - J2000
        val g = rad((357.529 + 0.98560028 * d).mod(360.0))
        val q = (280.459 + 0.98564736 * d).mod(360.0)
        return (q + 1.915 * sin(g) + 0.020 * sin(2 * g)).mod(360.0)
    }

    /** [illuminated] fraction 0..1 of the disc; [waxing] true while it grows towards full. */
    data class Phase(val illuminated: Double, val waxing: Boolean) {
        val name: String get() {
            val pct = illuminated * 100
            return when {
                pct < 2 -> "New moon"
                pct > 98 -> "Full moon"
                abs(pct - 50) < 4 -> if (waxing) "First quarter" else "Last quarter"
                pct < 50 -> if (waxing) "Waxing crescent" else "Waning crescent"
                else -> if (waxing) "Waxing gibbous" else "Waning gibbous"
            }
        }
    }

    fun moonPhase(epochMillis: Long): Phase {
        val jd = jd(epochMillis)
        val m = moonEcliptic(jd)
        val diff = (m.longitude - sunLongitude(jd)).mod(360.0)
        val elongation = deg(kotlin.math.acos(cos(rad(m.latitude)) * cos(rad(diff))))
        val phaseAngle = 180.0 - elongation // Meeus 48.3 with the moon much nearer than the sun
        return Phase((1 + cos(rad(phaseAngle))) / 2, diff < 180.0)
    }

    // ---- Rise, set and twilight ----

    /** One crossing of [threshold] altitude: [rising] true for rise, false for set. */
    data class Crossing(val epochMillis: Long, val rising: Boolean)

    /**
     * Every crossing of [threshold] by [altitude] between [from] and [from] + [spanMillis], found by stepping
     * [stepMillis] and halving to about 10 s. Altitude is a smooth function, so a 10-minute step cannot miss a
     * crossing except for a body that only grazes the threshold (both found or neither).
     */
    fun crossings(from: Long, spanMillis: Long, threshold: Double, stepMillis: Long = 600_000L, altitude: (Long) -> Double): List<Crossing> {
        val out = ArrayList<Crossing>()
        var t0 = from
        var a0 = altitude(t0) - threshold
        while (t0 < from + spanMillis) {
            val t1 = minOf(t0 + stepMillis, from + spanMillis)
            val a1 = altitude(t1) - threshold
            if ((a0 < 0) != (a1 < 0)) {
                var lo = t0
                var hi = t1
                var alo = a0
                while (hi - lo > 10_000L) {
                    val mid = (lo + hi) / 2
                    val am = altitude(mid) - threshold
                    if ((alo < 0) == (am < 0)) { lo = mid; alo = am } else hi = mid
                }
                out += Crossing((lo + hi) / 2, a0 < 0)
            }
            t0 = t1
            a0 = a1
        }
        return out
    }

    /** Standard altitudes: sunrise/sunset (refraction + semi-diameter), civil, nautical and astronomical twilight. */
    const val SUNRISE = -0.833
    const val CIVIL = -6.0
    const val NAUTICAL = -12.0
    const val ASTRONOMICAL = -18.0
    /** Moonrise/moonset for the moon's centre after parallax: refraction 0.567° + semi-diameter about 0.26°. */
    const val MOONRISE = -0.833

    fun sunAltitude(epochMillis: Long, lat: Double, lon: Double) = Sun.position(epochMillis, lat, lon).elevation

    private fun rad(d: Double) = Math.toRadians(d)
    private fun deg(r: Double) = Math.toDegrees(r)
    private fun acosSafe(x: Double) = kotlin.math.acos(x.coerceIn(-1.0, 1.0))
}
