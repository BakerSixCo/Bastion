package com.bastion.terminal.map

import com.bastion.terminal.map.MapStyle.Kind
import com.bastion.terminal.map.MapStyle.Source
import org.json.JSONObject
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertThrows
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

/** The MapLibre style for converted packs (gap plan 2.3, 2.5): local files only, packs stacked like today. */
class MapStyleTest {
    private val dir = "/storage/emulated/0/Android/media/com.bastion.terminal/maps-mbtiles"
    private fun s(pack: String, kind: Kind) = Source(pack, kind, "$dir/$pack.${kind.id}.mbtiles")

    private val all = listOf(
        s("sawtooths", Kind.TOPO), s("sawtooths", Kind.LAND), s("sawtooths", Kind.ELEV),
        s("state-id-roads", Kind.TOPO), s("state-id-roads", Kind.LAND), s("state-id-roads", Kind.ELEV),
        s("usa-overview", Kind.TOPO), s("sawtooths-sat", Kind.SAT),
    )

    private fun layerIds(json: String): List<String> {
        val layers = JSONObject(json).getJSONArray("layers")
        return (0 until layers.length()).map { layers.getJSONObject(it).getString("id") }
    }

    @Test
    fun packsStackOverviewThenStateThenLocal() {
        val ids = layerIds(MapStyle.build(all))
        assertEquals(listOf("background", "usa-overview-topo", "state-id-roads-topo", "sawtooths-topo",
            "state-id-roads-land", "sawtooths-land", "hillshade"), ids)
    }

    @Test
    fun elevationIsTerrariumFromTheStatePackOnly() {
        val st = JSONObject(MapStyle.build(all))
        val dem = st.getJSONObject("sources").getJSONObject("state-id-roads-elev")
        assertEquals("raster-dem", dem.getString("type"))
        assertEquals("terrarium", dem.getString("encoding"))
        assertFalse("one elevation source: no double shading", st.getJSONObject("sources").has("sawtooths-elev"))
        assertTrue("without a state pack the local one is used",
            JSONObject(MapStyle.build(all.filter { !it.pack.startsWith("state-") })).getJSONObject("sources").has("sawtooths-elev"))
    }

    @Test
    fun satelliteBaseUsesOnlySatelliteImagery() {
        val ids = layerIds(MapStyle.build(all, base = Kind.SAT, land = false, hillshade = false))
        assertEquals(listOf("background", "sawtooths-sat-sat"), ids)
    }

    @Test
    fun onlyLocalFilesEverReachTheStyle() {
        val json = MapStyle.build(all)
        assertTrue(MapStyle.isLocalOnly(json))
        assertTrue("mbtiles:///" in json)
        for (bad in listOf("https://tiles.example/x.mbtiles", "relative/x.mbtiles", "/x/../y.mbtiles", "/x/y.png", "http://a/b.mbtiles"))
            assertThrows(bad, IllegalArgumentException::class.java) { MapStyle.url(bad) }
        assertFalse(MapStyle.isLocalOnly("""{"sources":{"a":{"url":"https://example.com/t.json"}}}"""))
        assertFalse(MapStyle.isLocalOnly("""{"glyphs":"http://x/{fontstack}/{range}.pbf"}"""))
        assertTrue(MapStyle.isLocalOnly("""{"a":"asset://glyphs","b":"file:///x","c":"pmtiles://file:///y"}""".replace("pmtiles://file:///y", "pmtiles:///y")))
    }

    @Test
    fun convertedFileNamesAreRecognised() {
        val found = MapStyle.sourcesIn(listOf(File("/m/state-id-roads.topo.mbtiles"), File("/m/sawtooths.elev.mbtiles"),
            File("/m/notes.txt"), File("/m/x.mbtiles")))
        assertEquals(listOf("state-id-roads" to Kind.TOPO, "sawtooths" to Kind.ELEV), found.map { it.pack to it.kind })
        assertEquals("ranks", listOf(0, 1, 2), listOf("usa-overview", "state-mt", "sawtooths").map(MapStyle::rank))
    }
}
