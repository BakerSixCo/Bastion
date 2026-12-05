package com.bastion.terminal.map

/**
 * Least-recently-used cache for the map's tile images, sized in bytes, with a per-frame request budget.
 *
 * Why the budget: the map redraws whenever a tile arrives. If one frame asks for more tiles than the cache holds,
 * each arriving tile evicts one that is still on screen, the redraw asks for that one again, and the map never
 * settles. Seen on the S24+ on 2026-12-03: at a zoomed-out view over Idaho the topo layer and the shaded relief
 * evicted each other and the layers flickered with the map standing still (the old cache held 200 images; that view
 * asked for more). The standard remedy is a cache that holds at least one screen of tiles (osmdroid grows its tile
 * cache to the tiles in view; Android's "Caching Bitmaps" guide sizes bitmap caches in bytes). Here each frame may
 * ask for at most [frameBudget] tiles, which the cache can always hold; past that, only tiles already cached are
 * drawn and no new loads start, so the tiles in use stay put.
 *
 * Not thread-safe: the map uses it from the main thread only (drawing, and load results posted back to it).
 */
class TileCache<V : Any>(
    private val maxBytes: Long,
    /** Bytes of the largest tile expected; a larger one, once seen, lowers the budget. */
    largestTileBytes: Long,
    private val sizeOf: (V) -> Long,
) {
    private val map = LinkedHashMap<String, V>(64, 0.75f, true)
    private val frame = HashSet<String>()
    private var largest = largestTileBytes.coerceAtLeast(1)
    var bytes = 0L
        private set

    /** How many distinct tiles one frame may use: as many of the largest tile as the cache holds. */
    val frameBudget: Int get() = (maxBytes / largest).toInt().coerceAtLeast(1)

    val size: Int get() = map.size

    /** Call at the start of each draw. */
    fun beginFrame() = frame.clear()

    /** The cached tile, counted as used by this frame. */
    fun get(key: String): V? = map[key]?.also { frame.add(key) }

    /** True if this frame may load [key]: it is already counted, or the frame is still within its budget. */
    fun mayLoad(key: String): Boolean {
        if (key in frame) return true
        if (frame.size >= frameBudget) return false
        frame.add(key)
        return true
    }

    fun put(key: String, value: V) {
        map.remove(key)?.let { bytes -= sizeOf(it) }
        map[key] = value
        val size = sizeOf(value)
        bytes += size
        if (size > largest) largest = size
        val it = map.entries.iterator()
        while (bytes > maxBytes && it.hasNext()) {
            val eldest = it.next()
            if (eldest.key == key) break
            bytes -= sizeOf(eldest.value)
            it.remove()
        }
    }

    fun contains(key: String): Boolean = map.containsKey(key)
}
