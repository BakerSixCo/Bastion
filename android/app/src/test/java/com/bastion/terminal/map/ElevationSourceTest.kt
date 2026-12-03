package com.bastion.terminal.map

import org.junit.Assert.assertEquals
import org.junit.Test

/** Shaded relief stopped in a straight line near Meridian (S24+, 2026-12-03); each tile now picks its own pack. */
class ElevationSourceTest {
    // west, south, east, north, as the state packs on the S24+ (bounding boxes).
    private class P(val name: String, val b: DoubleArray, val area: Double)
    private val oregon = P("state-or", doubleArrayOf(-124.6, 41.99, -116.46, 46.3), 302_000.0)
    private val idaho = P("state-id", doubleArrayOf(-117.25, 41.99, -111.04, 49.0), 377_000.0)
    private val sawtooths = P("sawtooths", doubleArrayOf(-115.2, 43.8, -114.6, 44.3), 2_000.0)
    private val packs = listOf(oregon, idaho, sawtooths)

    private fun pick(w: Double, s: Double, e: Double, n: Double) =
        ElevationSource.order(packs, { it.b }, { it.area }, w, s, e, n).map { it.name }

    @Test
    fun aTileEastOfOregonsBoxIsShadedFromIdaho() {
        // Just east of Meridian: the old per-screen choice took Oregon here and left this tile blank.
        assertEquals(listOf("state-id"), pick(-116.3, 43.5, -116.2, 43.6))
    }

    @Test
    fun whereBoxesOverlapTheSmallerBoxGoesFirstAndTheOtherIsTheFallback() {
        assertEquals(listOf("state-or", "state-id"), pick(-116.9, 43.5, -116.8, 43.6))
        assertEquals(listOf("sawtooths", "state-id"), pick(-115.0, 44.0, -114.9, 44.1))
    }

    @Test
    fun aPackThatOnlyTouchesTheTileComesAfterOneThatHoldsItsCentre() {
        // The tile straddles Oregon's east edge; its centre is in Idaho only.
        assertEquals(listOf("state-id", "state-or"), pick(-116.5, 43.5, -116.3, 43.6))
    }

    @Test
    fun noPackNoTile() {
        assertEquals(emptyList<String>(), pick(-100.0, 40.0, -99.9, 40.1))
    }
}
