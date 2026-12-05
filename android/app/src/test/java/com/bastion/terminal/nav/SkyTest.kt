package com.bastion.terminal.nav

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import kotlin.math.abs
import kotlin.math.asin
import kotlin.math.cos

/**
 * The Sky tool's arithmetic against published references:
 * - Meeus, *Astronomical Algorithms* 2nd ed.: examples 12.a (sidereal time), 13.b (alt/az), 21.b (precession),
 *   47.a (moon position).
 * - US Naval Observatory, aa.usno.navy.mil API (fetched 2026-12-01): one-day sun/moon data for Boise (43.6150,
 *   -116.2023, UTC-7, 2026-12-01; SHA-256 ad542c34d8d15e73...), Sydney (-33.8688, 151.2093, UTC+10, 2026-06-21;
 *   309c21c295b47e10...), Fairbanks (64.8378, -147.7164, UTC-8, 2026-03-20; 2fdcfb999e03526a...), and primary moon
 *   phases from 2026-11-01 (54a56a4a55dcd5fc...). USNO gives whole minutes.
 */
class SkyTest {
    private fun millis(jd: Double) = Math.round((jd - 2440587.5) * 86_400_000.0)
    private fun utc(y: Int, mo: Int, d: Int, h: Int, mi: Int) =
        java.time.LocalDateTime.of(y, mo, d, h, mi).toInstant(java.time.ZoneOffset.UTC).toEpochMilli()

    @Test
    fun siderealTimeMeeus12a() {
        // 1987 April 10, 0h UT: 13h10m46.3668s
        assertEquals(197.693195, Sky.gmst(2446895.5), 1e-4)
    }

    @Test
    fun precessionMeeus21b() {
        val (ra, dec) = Sky.precess(41.054063, 49.227750, 2462088.69)
        assertEquals(41.547214, ra, 5e-4)
        assertEquals(49.348483, dec, 5e-4)
    }

    @Test
    fun altitudeAzimuthMeeus13b() {
        // Venus from Washington (38°55'17" N, 77°03'56" W), 1987 April 10 19:21:00 UT.
        val p = Sky.horizontal(347.3193375, -6.7198917, 2446896.30625, 38.921389, -77.065556)
        assertEquals("Meeus gives 68.0337° from south", 248.0337, p.azimuth, 0.01)
        assertEquals(15.1249, p.altitude, 0.01)
    }

    @Test
    fun moonMeeus47aWithinTheLowPrecisionBound() {
        val m = Sky.moonEcliptic(2448724.5)
        assertEquals(133.162655, m.longitude, 0.3)
        assertEquals(-3.229126, m.latitude, 0.2)
        assertEquals(Math.toDegrees(asin(6378.14 / 368409.7)), m.parallax, 0.01)
    }

    @Test
    fun moonPhasesMatchUsno() {
        val full = Sky.moonPhase(utc(2026, 11, 24, 14, 53))
        assertTrue("full ${full.illuminated}", full.illuminated > 0.98)
        val new = Sky.moonPhase(utc(2026, 12, 9, 0, 52))
        assertTrue("new ${new.illuminated}", new.illuminated < 0.02)
        val last = Sky.moonPhase(utc(2026, 12, 1, 6, 8))
        assertEquals(0.5, last.illuminated, 0.04)
        assertFalse(last.waxing)
        assertEquals("Last quarter", last.name)
        val first = Sky.moonPhase(utc(2026, 12, 17, 5, 42))
        assertEquals(0.5, first.illuminated, 0.04)
        assertTrue(first.waxing)
    }

    /** Local times (minutes after local midnight) of the crossings of one day. */
    private fun day(y: Int, mo: Int, d: Int, tzHours: Int, threshold: Double, alt: (Long) -> Double): List<Pair<Boolean, Int>> {
        val start = utc(y, mo, d, 0, 0) - tzHours * 3_600_000L
        return Sky.crossings(start, 86_400_000L, threshold, altitude = alt).map { it.rising to ((it.epochMillis - start) / 60_000L).toInt() }
    }

    private fun hm(h: Int, m: Int) = h * 60 + m

    private fun assertNear(what: String, expectedMinutes: Int, actual: Int?, tol: Int) {
        assertTrue("$what: expected ${expectedMinutes / 60}:${expectedMinutes % 60}, got ${actual?.let { "${it / 60}:${it % 60}" }}",
            actual != null && abs(actual - expectedMinutes) <= tol)
    }

    private data class Case(val name: String, val y: Int, val mo: Int, val d: Int, val tz: Int, val lat: Double, val lon: Double,
                            val civilBegin: Int, val rise: Int, val set: Int, val civilEnd: Int,
                            val moonRise: Int?, val moonSet: Int?, val tolSun: Int, val tolMoon: Int)

    private val cases = listOf(
        Case("Boise", 2026, 12, 1, -7, 43.6150, -116.2023, hm(7, 26), hm(7, 58), hm(17, 9), hm(17, 41), hm(0, 23), hm(13, 23), 2, 5),
        Case("Sydney", 2026, 6, 21, 10, -33.8688, 151.2093, hm(6, 32), hm(7, 0), hm(16, 54), hm(17, 22), hm(11, 25), hm(23, 39), 2, 5),
        Case("Fairbanks", 2026, 3, 20, -8, 64.8378, -147.7164, hm(7, 1), hm(7, 50), hm(20, 8), hm(20, 57), hm(7, 30), null, 3, 10),
    )

    @Test
    fun sunriseSunsetAndCivilTwilightMatchUsno() {
        for (c in cases) {
            val sun = { t: Long -> Sky.sunAltitude(t, c.lat, c.lon) }
            val rs = day(c.y, c.mo, c.d, c.tz, Sky.SUNRISE, sun)
            val civ = day(c.y, c.mo, c.d, c.tz, Sky.CIVIL, sun)
            assertNear("${c.name} sunrise", c.rise, rs.firstOrNull { it.first }?.second, c.tolSun)
            assertNear("${c.name} sunset", c.set, rs.firstOrNull { !it.first }?.second, c.tolSun)
            assertNear("${c.name} civil twilight begins", c.civilBegin, civ.firstOrNull { it.first }?.second, c.tolSun)
            assertNear("${c.name} civil twilight ends", c.civilEnd, civ.firstOrNull { !it.first }?.second, c.tolSun)
        }
    }

    @Test
    fun moonriseAndMoonsetMatchUsno() {
        for (c in cases) {
            val moon = { t: Long -> Sky.moonPlace(t, c.lat, c.lon).altitude }
            val x = day(c.y, c.mo, c.d, c.tz, Sky.MOONRISE, moon)
            c.moonRise?.let { assertNear("${c.name} moonrise", it, x.firstOrNull { e -> e.first }?.second, c.tolMoon) }
            if (c.moonSet == null) assertTrue("${c.name}: no moonset that day", x.none { !it.first })
            else assertNear("${c.name} moonset", c.moonSet, x.firstOrNull { !it.first }?.second, c.tolMoon)
        }
    }

    @Test
    fun polarisSitsAtTheLatitudeDueNorth() {
        for (lat in listOf(20.0, 43.6, 64.8)) for (hour in 0 until 24 step 3) {
            val p = Sky.place(Sky.POLARIS, utc(2026, 12, 1, hour, 0), lat, -116.2)
            assertEquals("altitude = latitude within Polaris' 0.74° circle", lat, p.altitude, 0.8)
            val off = minOf(p.azimuth, 360 - p.azimuth)
            assertTrue("within ${0.8 / cos(Math.toRadians(lat))}° of true north at $lat, got $off", off <= 0.8 / cos(Math.toRadians(lat)) + 0.01)
        }
    }

    @Test
    fun orionsBeltRisesNearlyDueEast() {
        // Mintaka sits 0.3° south of the celestial equator: it rises within about a degree of due east anywhere mid-latitude.
        val lat = 43.6150; val lon = -116.2023
        val mintaka = Sky.ORION_BELT.stars.last()
        val rise = Sky.crossings(utc(2026, 12, 1, 0, 0), 86_400_000L, 0.0) { Sky.place(mintaka, it, lat, lon).altitude }.first { it.rising }
        assertEquals(90.0, Sky.place(mintaka, rise.epochMillis, lat, lon).azimuth, 1.0)
    }
}
