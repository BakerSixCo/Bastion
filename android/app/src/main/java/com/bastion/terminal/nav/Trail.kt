package com.bastion.terminal.nav

import com.bastion.terminal.map.Geo
import kotlin.math.cos
import kotlin.math.max
import kotlin.math.sqrt

/**
 * A retrace trail: "walk back the way I came", as in Garmin TrackBack, Apple Watch Backtrack, Gaia and OsmAnd
 * (borrow-features trinity 2026-12-07, 3/3). The user starts it. GPS fixes are kept **in memory only** (2/3: no
 * stored track and no track file), so closing BASTION or restarting the phone loses the trail, and the screen says so first.
 *
 * Pure logic, unit-tested (`TrailTest`); [TrailSession] feeds it fixes. Every distance and bearing is computed here,
 * never by a model (the rule of [Nav]).
 */
internal class Trail {
    /** One kept fix. [gapBefore]: GPS was lost on the way here, so the line from the point before is straight, not walked. */
    data class Point(val lat: Double, val lon: Double, val accuracyM: Float, val elapsedMs: Long, val gapBefore: Boolean)

    private val pts = ArrayList<Point>()
    val points: List<Point> get() = pts

    /** Metres along the kept points, start to end. */
    var lengthM = 0.0
        private set

    val full: Boolean get() = pts.size >= MAX_POINTS

    /**
     * Keeps [f] if it is a usable new fix: accurate to [MAX_ACCURACY_M], at most [STALE_MS] old at [nowMs] (both on
     * the phone's monotonic clock, `SystemClock.elapsedRealtime`), newer than the last kept point, and at least
     * [MIN_STEP_M] or twice its own accuracy away from it, so GPS drift while standing still adds few points.
     */
    fun add(f: Nav.Fix, nowMs: Long): Boolean {
        val acc = f.accuracyM ?: return false
        val at = f.elapsedMs ?: return false
        if (acc > MAX_ACCURACY_M || nowMs - at > STALE_MS || full) return false
        val last = pts.lastOrNull()
        if (last == null) {
            pts += Point(f.lat, f.lon, acc, at, gapBefore = false)
            return true
        }
        if (at <= last.elapsedMs) return false
        val d = Geo.meters(last.lat, last.lon, f.lat, f.lon)
        if (d < max(MIN_STEP_M, 2.0 * acc)) return false
        // Moved a fair way with no usable fix for a while: the way between is not known.
        val gap = at - last.elapsedMs > GAP_MS && d > GAP_M
        pts += Point(f.lat, f.lon, acc, at, gap)
        lengthM += d
        return true
    }

    companion object {
        const val MAX_ACCURACY_M = 50f
        const val STALE_MS = 30_000L
        const val MIN_STEP_M = 15.0
        const val GAP_MS = 20_000L
        const val GAP_M = 50.0
        /** About 500 km at the smallest step; a few MB. */
        const val MAX_POINTS = 50_000
    }
}

/**
 * Guidance back along a [Trail], newest point first, one point at a time (Garmin TrackBack's way: the trail itself,
 * not a shortcut). It never jumps across the trail where it runs close to itself, such as the legs of a switchback,
 * while the user is still on the stretch being followed; only after the user has walked onto an earlier part of the
 * trail, away from that stretch, does it carry on from there.
 */
internal class Retrace(points: List<Trail.Point>) {
    private val pts = points.toList()
    /** Metres along the trail from its start to point i. */
    private val along = DoubleArray(pts.size)

    init {
        require(pts.isNotEmpty()) { "no trail" }
        for (i in 1 until pts.size) along[i] = along[i - 1] + Geo.meters(pts[i - 1].lat, pts[i - 1].lon, pts[i].lat, pts[i].lon)
    }

    /** Index of the trail point being walked to; -1 once back at the start. */
    var target = pts.size - 1
        private set

    /** The closest the user has come to [target] since it became the target. */
    private var closest = Double.MAX_VALUE

    /**
     * [toLat]/[toLon]: the point to walk to, [meters] and [bearing] (degrees true) straight to it. [toStartM]: from
     * here along the trail to its start. [offTrailM]: from the stretch being followed. [straight]: that stretch, or
     * the next, has no GPS fixes, so the line there is straight, not walked.
     */
    data class Step(
        val toLat: Double, val toLon: Double, val meters: Double, val bearing: Int, val toStartM: Double,
        val offTrailM: Double, val offTrail: Boolean, val straight: Boolean, val arrived: Boolean,
    )

    fun update(f: Nav.Fix): Step {
        val r = max(ARRIVE_M, (f.accuracyM ?: 0f).toDouble())
        // Walked onto an earlier part of the trail, well away from the stretch being followed: carry on from there.
        if (target >= 0 && offTrail(f) > max(OFF_M, 2 * r)) {
            val j = (0 until target).firstOrNull { dist(f, pts[it]) <= r }
            if (j != null) moveTo(j)
        }
        // Reached the point; or came within 2r of it and is now walking on past it (a cut corner); or is already
        // beyond it, near the line of the stretch that ends there (it became the target only after it was passed).
        while (target >= 0) {
            val d = dist(f, pts[target])
            if (d < closest) closest = d
            val beyond = target + 1 < pts.size && beyondEnd(f, pts[target + 1], pts[target], 2 * r)
            if (d <= r || (closest <= 2 * r && d >= closest + PASSED_M) || beyond) moveTo(target - 1) else break
        }
        if (target < 0) {
            val s = pts[0]
            val d = dist(f, s)
            return Step(s.lat, s.lon, d, Nav.bearingDeg(f.lat, f.lon, s.lat, s.lon), d, d, false, false, arrived = true)
        }
        val t = pts[target]
        val d = dist(f, t)
        val off = offTrail(f)
        val straight = t.gapBefore || (target + 1 < pts.size && pts[target + 1].gapBefore)
        return Step(
            t.lat, t.lon, d, Nav.bearingDeg(f.lat, f.lon, t.lat, t.lon), d + along[target],
            off, off > max(OFF_M, 2 * r), straight, arrived = false,
        )
    }

    private fun moveTo(i: Int) {
        target = i
        closest = Double.MAX_VALUE
    }

    /** Distance from the stretch being followed: from the point walked from (target + 1) to [target]. */
    private fun offTrail(f: Nav.Fix): Double {
        val b = pts[target]
        if (target + 1 >= pts.size) return dist(f, b)
        return toSegment(f, pts[target + 1], b)
    }

    companion object {
        const val ARRIVE_M = 15.0
        const val PASSED_M = 10.0
        const val OFF_M = 50.0

        fun dist(f: Nav.Fix, p: Trail.Point) = Geo.meters(f.lat, f.lon, p.lat, p.lon)

        /** Is [f] past [b] going from [a], within [width] metres of the line a–b and of b itself? */
        fun beyondEnd(f: Nav.Fix, a: Trail.Point, b: Trail.Point, width: Double): Boolean {
            val k = cos(Math.toRadians(a.lat))
            val m = 111_320.0
            val bx = (b.lon - a.lon) * k * m; val by = (b.lat - a.lat) * m
            val px = (f.lon - a.lon) * k * m; val py = (f.lat - a.lat) * m
            val len2 = bx * bx + by * by
            if (len2 == 0.0) return false
            val t = (px * bx + py * by) / len2
            val lateral = kotlin.math.abs(px * by - py * bx) / sqrt(len2)
            return t >= 1.0 && lateral <= width && dist(f, b) <= 2 * width
        }

        /** Metres from [f] to the segment a–b, on a local flat projection (fine at trail-point spacing). */
        fun toSegment(f: Nav.Fix, a: Trail.Point, b: Trail.Point): Double {
            val k = cos(Math.toRadians(a.lat))
            val m = 111_320.0
            val bx = (b.lon - a.lon) * k * m; val by = (b.lat - a.lat) * m
            val px = (f.lon - a.lon) * k * m; val py = (f.lat - a.lat) * m
            val len2 = bx * bx + by * by
            val t = if (len2 == 0.0) 0.0 else ((px * bx + py * by) / len2).coerceIn(0.0, 1.0)
            val dx = px - t * bx; val dy = py - t * by
            return sqrt(dx * dx + dy * dy)
        }
    }
}
