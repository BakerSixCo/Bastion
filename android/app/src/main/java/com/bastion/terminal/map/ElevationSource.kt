package com.bastion.terminal.map

/**
 * Which pack's elevation draws one computed tile (shaded relief, steepness, sun and shade).
 *
 * Chosen per tile, not per screen: the screen used to take one pack (the one whose box holds the centre), so shading
 * stopped in a straight line where that pack's box ended, although the next state's elevation was on the phone
 * (seen on the S24+ 2026-12-03 near Meridian, where Oregon's box ends at 116.46° W). Per-tile choice is how map
 * engines join overlapping raster sources. One pack per tile, so overlaps are never shaded twice.
 *
 * Order: packs whose box holds the tile's centre, smallest box first (the most local data), then packs that only
 * touch the tile. The caller draws the first one that has the tile and skips those that do not.
 */
object ElevationSource {
    fun <T> order(
        packs: List<T>, bounds: (T) -> DoubleArray, area: (T) -> Double,
        west: Double, south: Double, east: Double, north: Double,
    ): List<T> {
        val lat = (south + north) / 2; val lon = (west + east) / 2
        return packs
            .filter { val b = bounds(it); b[0] <= east && b[2] >= west && b[1] <= north && b[3] >= south }
            .sortedWith(compareBy({ val b = bounds(it); if (lat in b[1]..b[3] && lon in b[0]..b[2]) 0 else 1 }, { area(it) }))
    }
}
