package com.bastion.terminal.map

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * The map flickered on the S24+ (2026-12-03): a view asked for more tiles than the cache held, so each tile that
 * arrived evicted one still on screen and the redraw asked for it again, forever. These tests replay that loop.
 */
class TileCacheTest {
    private val tile = 4L // bytes per tile in these tests

    /** One "frame" of the map: ask for every key, start a load for the misses the cache allows; return the loads. */
    private fun frame(cache: TileCache<String>, keys: List<String>, budgeted: Boolean): List<String> {
        cache.beginFrame()
        return keys.filter { k -> cache.get(k) == null && (!budgeted || cache.mayLoad(k)) }
    }

    /** Runs frames until no load starts (the map settles) or [limit] frames pass; returns the frames it took. */
    private fun settle(cache: TileCache<String>, keys: List<String>, budgeted: Boolean, limit: Int = 50): Int {
        repeat(limit) { n ->
            val loads = frame(cache, keys, budgeted)
            if (loads.isEmpty()) return n
            loads.forEach { cache.put(it, it) } // each arrival triggers the next redraw
        }
        return limit
    }

    @Test
    fun aViewLargerThanTheCacheSettlesInsteadOfThrashing() {
        val keys = (1..15).map { "z9/$it" } // the view asks for 15 tiles; the cache holds 10
        val budgeted = TileCache<String>(maxBytes = 10 * tile, largestTileBytes = tile) { tile }
        assertEquals(10, budgeted.frameBudget)
        assertTrue("the budgeted map settles", settle(budgeted, keys, budgeted = true) < 5)
        // The same ten tiles stay cached frame after frame: nothing on screen changes.
        val shown = keys.filter { budgeted.contains(it) }
        repeat(5) { assertTrue(frame(budgeted, keys, budgeted = true).isEmpty()) }
        assertEquals(shown, keys.filter { budgeted.contains(it) })

        // Without the budget the same view never settles: the bug as it was.
        val plain = TileCache<String>(maxBytes = 10 * tile, largestTileBytes = tile) { tile }
        assertEquals(50, settle(plain, keys, budgeted = false))
    }

    @Test
    fun aViewThatFitsLoadsEveryTile() {
        val keys = (1..8).map { "z9/$it" }
        val cache = TileCache<String>(maxBytes = 10 * tile, largestTileBytes = tile) { tile }
        assertTrue(settle(cache, keys, budgeted = true) <= 1)
        assertTrue(keys.all { cache.contains(it) })
    }

    @Test
    fun evictsLeastRecentlyUsedByBytes() {
        val cache = TileCache<String>(maxBytes = 10, largestTileBytes = 4) { it.length.toLong() }
        cache.put("a", "aaaa"); cache.put("b", "bbbb")
        cache.get("a") // a is now newer than b
        cache.put("c", "cccc") // 12 bytes > 10: b goes
        assertTrue(cache.contains("a")); assertFalse(cache.contains("b")); assertTrue(cache.contains("c"))
        assertEquals(8, cache.bytes)
        cache.put("c", "cc") // replacing a tile does not count it twice
        assertEquals(6, cache.bytes)
    }

    @Test
    fun aLargerTileThanExpectedLowersTheFrameBudget() {
        val cache = TileCache<String>(maxBytes = 40, largestTileBytes = 4) { it.length.toLong() }
        assertEquals(10, cache.frameBudget)
        cache.put("big", "12345678")
        assertEquals(5, cache.frameBudget)
    }

    @Test
    fun aTileLargerThanTheWholeCacheIsStillKeptAlone() {
        val cache = TileCache<String>(maxBytes = 4, largestTileBytes = 4) { it.length.toLong() }
        cache.put("a", "aaaa")
        cache.put("big", "bigbigbig")
        assertTrue(cache.contains("big")); assertFalse(cache.contains("a"))
    }
}
