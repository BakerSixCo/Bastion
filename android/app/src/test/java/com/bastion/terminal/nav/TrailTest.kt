package com.bastion.terminal.nav

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File
import java.util.Random
import kotlin.math.cos
import kotlin.math.exp
import kotlin.math.hypot
import kotlin.math.sin
import kotlin.math.sqrt

/**
 * The retrace trail (borrow-features trinity 12-07). Pass: a forked walk followed back, with gaps shown, and nothing
 * stored. Walks are simulated in metres east/north of a start point, with GPS noise; the screen-off part is checked
 * on the emulator (`docs/status.md`).
 */
class TrailTest {

    private val lat0 = 43.6
    private val lon0 = -116.2
    private val k = cos(Math.toRadians(lat0))

    /** A position [east]/[north] metres from the start. */
    private fun fix(east: Double, north: Double, acc: Float? = 5f, at: Long) =
        Nav.Fix(lat0 + north / 111_195.0, lon0 + east / (111_195.0 * k), acc, 0L, at)

    /**
     * Phone GPS error, one value a second: a first-order Gauss-Markov process (the standard GPS error model; the
     * chipset's own filter makes the error drift slowly rather than jump every second), [sigma] metres per axis.
     */
    private class GpsNoise(private val rnd: Random, private val sigma: Double, tauS: Double = 30.0) {
        private val a = exp(-1.0 / tauS)
        private val b = sigma * sqrt(1 - a * a)
        private var e = rnd.nextGaussian() * sigma
        private var n = rnd.nextGaussian() * sigma
        fun next(): Pair<Double, Double> {
            e = a * e + b * rnd.nextGaussian(); n = a * n + b * rnd.nextGaussian()
            return e to n
        }
    }

    /** A sample of a walk: where the walker really is, and how far along the walked line that is. */
    private data class Sample(val e: Double, val n: Double, val along: Double)

    /** Samples every [stepM] metres along the polyline [v]. */
    private fun walk(v: List<Pair<Double, Double>>, stepM: Double): List<Sample> {
        val out = ArrayList<Sample>()
        var along = 0.0
        var carry = 0.0
        out += Sample(v[0].first, v[0].second, 0.0)
        for (i in 1 until v.size) {
            val (ax, ay) = v[i - 1]; val (bx, by) = v[i]
            val len = hypot(bx - ax, by - ay)
            var s = stepM - carry
            while (s <= len) {
                out += Sample(ax + (bx - ax) * s / len, ay + (by - ay) * s / len, along + s)
                s += stepM
            }
            carry = len - (s - stepM)
            along += len
        }
        return out
    }

    /** Records [samples], one fix per second, with GPS noise; fixes in [lost] (sample indexes) never arrive. */
    private fun record(samples: List<Sample>, rnd: Random, sigma: Double = 3.0, lost: IntRange = IntRange.EMPTY): Pair<Trail, List<Double>> {
        val t = Trail()
        val trueAlong = ArrayList<Double>()
        val noise = GpsNoise(rnd, sigma)
        samples.forEachIndexed { i, s ->
            val (ne, nn) = noise.next()
            if (i in lost) return@forEachIndexed
            val at = 1_000L * (i + 1)
            if (t.add(fix(s.e + ne, s.n + nn, at = at), at)) trueAlong += s.along
        }
        return t to trueAlong
    }

    private class Followed(
        val arrived: Boolean, val worstAhead: Double, val worstBehind: Double, val straightSeen: Boolean,
        val targets: List<Int>, val farthest: Double,
    )

    /**
     * Walks [back] (true positions, in order) with noise, one fix a second, and checks where the guidance points:
     * how far ahead of the walker, along the trail, the target is ([worstAhead]), and how far behind ([worstBehind]).
     * A jump across a switchback or a skipped spur shows as a target hundreds of metres along the trail away.
     */
    private fun follow(
        trail: Trail, trueAlong: List<Double>, back: List<Sample>, rnd: Random,
        skipWhile: (Retrace.Step) -> Boolean = { false }, ignoreAt: (Sample) -> Boolean = { false },
    ): Followed {
        val r = Retrace(trail.points)
        var ahead = 0.0; var behind = 0.0; var straight = false; var far = 0.0
        val targets = ArrayList<Int>()
        var last: Retrace.Step? = null
        val noise = GpsNoise(rnd, 3.0)
        back.forEachIndexed { i, s ->
            val (ne, nn) = noise.next()
            val step = r.update(fix(s.e + ne, s.n + nn, at = 1_000L * i))
            last = step
            targets += r.target
            if (step.straight) straight = true
            if (step.arrived || skipWhile(step) || ignoreAt(s)) return@forEachIndexed
            if (step.meters > far) far = step.meters
            val d = s.along - trueAlong[r.target]
            if (d > ahead) ahead = d
            if (-d > behind) behind = -d
        }
        return Followed(last?.arrived == true, ahead, behind, straight, targets, far)
    }

    /** The reverse of a walk: the same line from its end, with the outbound "along" kept for comparison. */
    private fun reverse(v: List<Pair<Double, Double>>, stepM: Double): List<Sample> {
        val total = walk(v, 1.0).last().along
        return walk(v.reversed(), stepM).map { Sample(it.e, it.n, total - it.along) }
    }

    @Test
    fun keepsOnlyAccurateFreshFixesThatMoved() {
        val t = Trail()
        assertTrue(t.add(fix(0.0, 0.0, at = 1_000), 1_000))
        assertFalse("inaccurate", t.add(fix(0.0, 30.0, acc = 60f, at = 2_000), 2_000))
        assertFalse("no accuracy", t.add(fix(0.0, 30.0, acc = null, at = 3_000), 3_000))
        assertFalse("stale", t.add(fix(0.0, 30.0, at = 4_000), 40_000))
        assertFalse("GPS wander", t.add(fix(0.0, 6.0, at = 5_000), 5_000))
        assertFalse("within its own accuracy", t.add(fix(0.0, 20.0, acc = 25f, at = 6_000), 6_000))
        assertFalse("under the 15 m step", t.add(fix(0.0, 12.0, at = 6_500), 6_500))
        assertTrue(t.add(fix(0.0, 16.0, at = 7_000), 7_000))
        assertFalse("same fix again", t.add(fix(0.0, 40.0, at = 7_000), 7_000))
        assertEquals(2, t.points.size)
        assertEquals(16.0, t.lengthM, 0.2)
    }

    @Test
    fun marksTheStretchWhereFixesWereLostAndNotAStop() {
        val t = Trail()
        var at = 1_000L
        fun go(north: Double) = t.add(fix(0.0, north, at = at), at)
        for (n in 0..7) { go(n * 16.0); at += 10_000 }          // 112 m, a fix every 10 s
        at += 90_000                                              // 90 s with no fix while walking on
        assertTrue(go(112.0 + 140))
        at += 600_000                                             // 10 minutes standing still, then on
        assertTrue(go(112.0 + 156))
        val gaps = t.points.mapIndexedNotNull { i, p -> i.takeIf { p.gapBefore } }
        assertEquals(listOf(8), gaps)
    }

    /**
     * Out along a track, a spur to a viewpoint and back, then on. Walked back, it turns into the spur at the junction,
     * as walked, and always points at a trail point near the walker. Near the spur's tip, where its two legs lie on
     * one line, it may turn back a little before the tip: that is the same line, not a shortcut.
     */
    @Test
    fun forkedWalkFollowedBackTakesTheWayWalkedAndGetsHome() {
        val v = listOf(0.0 to 0.0, 0.0 to 300.0, 250.0 to 300.0, 0.0 to 300.0, 0.0 to 600.0)
        repeat(20) { seed ->
            val rnd = Random(100L + seed)
            val (trail, along) = record(walk(v, 1.4), rnd)
            // The simulated walker goes on to the tip even after the arrow has turned back; not measured there.
            val f = follow(trail, along, reverse(v, 1.4), rnd, ignoreAt = { hypot(it.e - 250, it.n - 300) < 60 })
            assertTrue("arrived (seed $seed)", f.arrived)
            assertTrue("next point at most 60 m away, was ${f.farthest} (seed $seed)", f.farthest <= 60)
            assertTrue("never back up the trail (seed $seed)", f.targets.zipWithNext().all { (a, b) -> b <= a })
            // Into the spur at the junction: some target lay at least 200 m along the spur (it is 250 m long).
            assertTrue("took the spur (seed $seed)", f.targets.any { it >= 0 && along[it] in 500.0..600.0 })
        }
    }

    /** Skipping the spur on the way back: once well off the spur and on the earlier track, it carries on from there. */
    @Test
    fun skippedSpurCarriesOnFromTheEarlierTrack() {
        val v = listOf(0.0 to 0.0, 0.0 to 300.0, 250.0 to 300.0, 0.0 to 300.0, 0.0 to 600.0)
        val rnd = Random(2)
        val (trail, along) = record(walk(v, 1.4), rnd)
        val back = walk(listOf(0.0 to 600.0, 0.0 to 0.0), 1.4)
        val r = Retrace(trail.points)
        var arrived = false
        back.forEachIndexed { i, s ->
            val step = r.update(fix(s.e, s.n, at = 1_000L * i))
            if (s.n < 200 && !step.arrived) assertTrue("on the first track below the junction", along[r.target] < 300)
            arrived = step.arrived
        }
        assertTrue(arrived)
    }

    /** Switchback legs 20 m apart: followed back leg by leg, never across the slope to the leg below. */
    @Test
    fun switchbacksAreFollowedLegByLeg() {
        val v = listOf(0.0 to 0.0, 150.0 to 0.0, 150.0 to 20.0, 0.0 to 20.0, 0.0 to 40.0, 150.0 to 40.0, 150.0 to 60.0, 0.0 to 60.0)
        repeat(20) { seed ->
            val rnd = Random(10L + seed)
            val (trail, along) = record(walk(v, 1.4), rnd)
            val f = follow(trail, along, reverse(v, 1.4), rnd)
            assertTrue("arrived (seed $seed)", f.arrived)
            // A jump across to the leg below would show as 150 m or more along the trail.
            assertTrue("ahead ${f.worstAhead} (seed $seed)", f.worstAhead <= 75)
            assertTrue("behind ${f.worstBehind} (seed $seed)", f.worstBehind <= 45)
        }
    }

    /** A 5 km walk with two minutes of lost GPS, recorded and followed back: one gap, shown as straight, and home. */
    @Test
    fun fiveKilometreWalkWithLostGpsFollowedBack() = repeat(20) { seed ->
        val rnd = Random(7L + seed)
        val v = arrayListOf(0.0 to 0.0)
        var heading = 0.0
        while (v.size < 26) {   // 25 legs of 200 m
            heading += Math.toRadians(rnd.nextDouble() * 120 - 60)
            val (e, n) = v.last()
            v += e + 200 * sin(heading) to n + 200 * cos(heading)
        }
        val samples = walk(v, 1.4)
        val lostFrom = samples.indexOfFirst { it.along >= 2_500 }
        val (trail, along) = record(samples, rnd, sigma = 4.0, lost = lostFrom until lostFrom + 120)
        assertEquals("one gap (seed $seed)", 1, trail.points.count { it.gapBefore })
        // GPS error makes a recorded line a little longer than the walk; a scribble would be far longer.
        assertTrue("about 5 km, was ${trail.lengthM}", trail.lengthM in 4_800.0..5_500.0)
        val f = follow(trail, along, reverse(v, 1.4), rnd, skipWhile = { it.straight })
        assertTrue("arrived (seed $seed)", f.arrived)
        assertTrue("the gap is shown as straight (seed $seed)", f.straightSeen)
        assertTrue("ahead ${f.worstAhead} (seed $seed)", f.worstAhead <= 75)
        assertTrue("behind ${f.worstBehind} (seed $seed)", f.worstBehind <= 45)
        println("5 km seed $seed: ${trail.points.size} points, ${trail.lengthM.toInt()} m, worst ahead ${f.worstAhead.toInt()} m, behind ${f.worstBehind.toInt()} m")
    }

    /** Ten minutes standing still, one fix a second: GPS drift adds a few points, not a scribble (bound measured). */
    @Test
    fun standingStillDrawsNoScribble() {
        repeat(20) { seed ->
            val noise = GpsNoise(Random(20L + seed), 4.0)
            val t = Trail()
            for (i in 1..600) {
                val (e, n) = noise.next()
                t.add(fix(e, n, at = 1_000L * i), 1_000L * i)
            }
            assertTrue("seed $seed: ${t.points.size} points, ${t.lengthM} m", t.points.size <= 6 && t.lengthM < 80)
            println("still seed $seed: ${t.points.size} points, ${t.lengthM.toInt()} m")
        }
    }

    @Test
    fun startedAwayFromTheTrailPointsToItsEnd() {
        val (trail, _) = record(walk(listOf(0.0 to 0.0, 0.0 to 300.0), 1.4), Random(3))
        val step = Retrace(trail.points).update(fix(200.0, 300.0, at = 1_000))
        assertTrue(step.offTrail)
        assertFalse(step.arrived)
        assertEquals(trail.points.size - 1, Retrace(trail.points).target)
        assertEquals(270.0, step.bearing.toDouble(), 3.0)   // due west, back to the trail's end
    }

    private fun src(path: String): String {
        val root = sequenceOf(File("src/main"), File("app/src/main")).first { it.isDirectory }
        return root.walkTopDown().first { it.invariantSeparatorsPath.endsWith(path) }.readText()
    }

    /** In memory only (trinity 2/3): no file, preference, database or saved UI state, and no GPX. */
    @Test
    fun theTrailIsNeverStored() {
        val banned = listOf(
            "SharedPreferences", "openFileOutput", "FileOutputStream", "java.io", "File(", "SQLite", "Room", "DataStore",
            "rememberSaveable", "writeText", "writeBytes", "gpx", "GPX", "ContentResolver", "MediaStore",
        )
        for (f in listOf("nav/Trail.kt", "nav/TrailSession.kt", "ui/TrailScreen.kt")) {
            val s = src(f)
            banned.forEach { assertFalse("$f uses $it", s.contains(it)) }
        }
    }

    @Test
    fun theScreenSaysItIsMemoryOnlyAndWhatTheArrowDoesNotKnow() {
        val s = src("ui/TrailScreen.kt")
        val first = s.indexOf("Text(TrailText.MEMORY_ONLY")
        assertTrue("memory-only notice shown before any button", first in 0 until s.indexOf("TrailSession.Mode.OFF ->"))
        assertTrue(s.contains("Text(TrailText.NOT_KNOWN"))
        assertTrue(s.contains("TrailText.STRAIGHT"))
        // The background service keeps GPS coming with the screen off while a trail is on.
        assertTrue(src("BastionService.kt").contains("isEnabled(app) || TrailSession.mode() != TrailSession.Mode.OFF"))
    }
}
