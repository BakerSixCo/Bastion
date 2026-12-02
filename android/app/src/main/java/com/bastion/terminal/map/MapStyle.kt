package com.bastion.terminal.map

import org.json.JSONArray
import org.json.JSONObject

/**
 * MapLibre style JSON for BASTION's converted map packs (gap plan 2.3, MapLibre spike). Pure Kotlin: no MapLibre
 * classes, so it is JVM-tested (`MapStyleTest`) and shared by the spike and a later migration.
 *
 * - Sources are local files only (`mbtiles://` + absolute path, from `tools/map-convert`); [isLocalOnly] rejects any
 *   other scheme, so a style can never make MapLibre reach the network.
 * - Packs stack like the custom renderer: overview under state packs under local packs.
 * - Terrarium elevation is declared here (`raster-dem` with `"encoding": "terrarium"`): MapLibre's Android code API
 *   cannot set the encoding.
 * - No glyphs or sprites: labels stay in BASTION's own overlay (no remote glyph URL is allowed).
 */
object MapStyle {
    enum class Kind(val id: String) { TOPO("topo"), SAT("sat"), LAND("land"), ELEV("elev") }

    /** One converted file: [path] is absolute, e.g. `/storage/emulated/0/Android/media/.../sawtooths.topo.mbtiles`. */
    data class Source(val pack: String, val kind: Kind, val path: String)

    val ALLOWED_SCHEMES = listOf("mbtiles://", "pmtiles://", "file://", "asset://")
    const val BACKGROUND = "#DDE3DA"
    const val LAND_OPACITY = 0.45

    /** Overview 0, state packs 1, local packs 2 (drawn in that order, so the most detailed is on top). */
    fun rank(pack: String): Int {
        val n = pack.lowercase()
        return when {
            "overview" in n -> 0
            n.startsWith("state-") -> 1
            else -> 2
        }
    }

    /** `mbtiles:///abs/path.mbtiles`; refuses anything that is not an absolute path to an .mbtiles file. */
    fun url(path: String): String {
        require(path.startsWith("/") && path.endsWith(".mbtiles") && "://" !in path && ".." !in path) { "not a local .mbtiles path" }
        return "mbtiles://$path"
    }

    /**
     * The style. [base] is the background imagery (topo or satellite; packs without it are skipped for that layer).
     * [hillshade] uses one elevation source: the most detailed state pack's if there is one, else the most detailed
     * other pack's (spike simplification: no double shading where packs overlap).
     */
    fun build(sources: List<Source>, base: Kind = Kind.TOPO, land: Boolean = true, hillshade: Boolean = true): String {
        require(base == Kind.TOPO || base == Kind.SAT) { "base is topo or satellite" }
        val sorted = sources.sortedWith(compareBy<Source>({ rank(it.pack) }, { it.pack }))
        val srcJson = JSONObject()
        val layers = JSONArray().put(JSONObject().put("id", "background").put("type", "background")
            .put("paint", JSONObject().put("background-color", BACKGROUND)))

        fun id(s: Source) = "${s.pack}-${s.kind.id}"
        fun rasterSource(s: Source) = JSONObject().put("type", "raster").put("url", url(s.path)).put("tileSize", 256)

        for (s in sorted.filter { it.kind == base }) {
            srcJson.put(id(s), rasterSource(s))
            layers.put(JSONObject().put("id", id(s)).put("type", "raster").put("source", id(s)))
        }
        if (land) for (s in sorted.filter { it.kind == Kind.LAND }) {
            srcJson.put(id(s), rasterSource(s))
            layers.put(JSONObject().put("id", id(s)).put("type", "raster").put("source", id(s))
                .put("paint", JSONObject().put("raster-opacity", LAND_OPACITY)))
        }
        if (hillshade) {
            val elev = sorted.filter { it.kind == Kind.ELEV }
            val pick = elev.lastOrNull { rank(it.pack) == 1 } ?: elev.lastOrNull()
            if (pick != null) {
                srcJson.put(id(pick), JSONObject().put("type", "raster-dem").put("url", url(pick.path))
                    .put("tileSize", 256).put("encoding", "terrarium"))
                layers.put(JSONObject().put("id", "hillshade").put("type", "hillshade").put("source", id(pick))
                    .put("paint", JSONObject().put("hillshade-exaggeration", 0.4)))
            }
        }
        val style = JSONObject().put("version", 8).put("name", "BASTION offline").put("sources", srcJson).put("layers", layers)
        return style.toString().also { check(isLocalOnly(it)) { "style names a non-local source" } }
    }

    /** True when every `scheme://` in [styleJson] is one of [ALLOWED_SCHEMES] (no http, https or anything else). */
    fun isLocalOnly(styleJson: String): Boolean =
        Regex("""([A-Za-z][A-Za-z0-9+.-]*)://""").findAll(styleJson).all { m -> ALLOWED_SCHEMES.any { it == m.value } }

    /** Finds converted files named `<pack>.<kind>.mbtiles` (as `tools/map-convert` writes them). */
    fun sourcesIn(files: List<java.io.File>): List<Source> = files.mapNotNull { f ->
        val m = Regex("""^(.+)\.(topo|sat|land|elev)\.mbtiles$""").find(f.name) ?: return@mapNotNull null
        Source(m.groupValues[1], Kind.entries.first { it.id == m.groupValues[2] }, f.absolutePath.replace('\\', '/'))
    }
}
