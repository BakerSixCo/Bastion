package com.bastion.terminal.ui

import com.bastion.terminal.map.Guidance
import androidx.compose.foundation.layout.height
import androidx.compose.runtime.DisposableEffect
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.gestures.detectTransformGestures
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.activity.compose.BackHandler
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.FilledTonalButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.material3.FilterChip
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField

import androidx.compose.material3.Slider
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clipToBounds
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.FilterQuality
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.PathEffect
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.text.TextMeasurer
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.drawText
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.rememberTextMeasurer
import androidx.compose.ui.unit.IntOffset
import androidx.compose.ui.unit.IntSize
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.bastion.terminal.link.Cot
import com.bastion.terminal.link.LinkClient
import com.bastion.terminal.link.TakContact
import com.bastion.terminal.map.Dem
import com.bastion.terminal.map.ElevationSource
import com.bastion.terminal.map.Geo
import com.bastion.terminal.map.PackLabel
import com.bastion.terminal.map.MapPack
import com.bastion.terminal.map.Mgrs
import com.bastion.terminal.map.MapPacks
import com.bastion.terminal.map.TerrainRoute
import com.bastion.terminal.map.RoadGraph
import com.bastion.terminal.map.TileCache
import com.bastion.terminal.nav.LocationSource
import com.bastion.terminal.nav.GpsReading
import com.bastion.terminal.nav.Nav
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import java.util.Locale
import kotlin.math.ceil
import kotlin.math.floor
import kotlin.math.ln
import kotlin.math.pow
import kotlin.math.roundToInt

/**
 * Map tab: an offline map drawn from the packs on the phone, all of them
 * together as one map (a country overview under state maps under detailed
 * local ones). Layers can be switched on and off; a long press picks a place
 * to route to or from. Nothing here goes online — every tile comes out of a
 * pack file.
 */
@Composable
fun MapScreen(modifier: Modifier = Modifier) {
    val ctx = LocalContext.current
    val store = remember { MapPacks.get(ctx) }
    val packs by store.packs.collectAsState()
    val problems by store.problems.collectAsState()
    var scanned by remember { mutableStateOf(false) }
    LaunchedEffect(Unit) { store.rescan(); scanned = true }

    if (packs.isEmpty()) {
        Column(modifier.fillMaxSize().padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
            if (scanned) {
                Text(
                    "No map on this phone yet. BASTION never goes online, so maps are made on a PC and copied over:\n\n" +
                        "1. On the PC run one of\n" +
                        "   tools\\map-build.ps1 -Name myarea -Center lat,lon -RadiusKm 10 -Push\n" +
                        "   tools\\map-build.ps1 -State ID -Push -Sd\n" +
                        "2. Come back here.\n\n" +
                        "A 20 km area in full detail is about 20 MB. A whole state is a few GB and belongs on the SD card. " +
                        "Each map has the topographic map, public land, Forest roads, trails and elevation " +
                        "(for steepness, shading and walking routes). Several maps show together as one.",
                    style = MaterialTheme.typography.bodyMedium,
                )
                problems.forEach { Text("Could not open $it", color = MaterialTheme.colorScheme.error, style = MaterialTheme.typography.bodySmall) }
                Text("Folder: " + (store.folders().firstOrNull()?.path ?: "-"), style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
        }
        return
    }
    MapView(store, packs, modifier)
}

/** Raster layers the map computes itself from a pack's elevation. */
private const val SLOPE = "slope"
private const val SHADE = "shade"
private const val GRID = "grid"
private const val SAT = "sat"
private const val SUN = "sun"
private const val TRAILS = "trails"
private const val MOTO = "mototrails"

/** Pack layers that sit under "Extras" in the Layers list and start switched off. */
private val EXTRAS = setOf("military")
private data class LayerStyle(val color: Color, val width: Float, val dash: Boolean = false, val fill: Color? = null)

private val STYLES = mapOf(
    "roads" to LayerStyle(Color(0xFFB34700), 3f),
    "mototrails" to LayerStyle(Color(0xFF7B1FA2), 2.5f, dash = true),
    "trails" to LayerStyle(Color(0xFFD50000), 2.5f, dash = true),
    "water" to LayerStyle(Color(0xFF1565C0), 1.6f),
    "wilderness" to LayerStyle(Color(0xFF1B5E20), 3f, fill = Color(0x221B5E20)),
    "military" to LayerStyle(Color(0xFF4E342E), 3f, dash = true),
)

/** The kinds of place still shown when zoomed well out. */
private val FAR_KINDS = setOf("Hospital", "Fuel", "Pharmacy", "Water", "Police", "Fire station", "Ranger station")

/** Letter and colour for each kind of place. */
private val PLACE_MARKS = mapOf(
    "Fuel" to ("F" to Color(0xFF5D4037)), "Groceries" to ("G" to Color(0xFF2E7D32)),
    "Convenience store" to ("S" to Color(0xFF558B2F)), "Water" to ("W" to Color(0xFF1565C0)),
    "Pharmacy" to ("P" to Color(0xFFAD1457)), "Hospital" to ("H" to Color(0xFFD50000)),
    "Clinic" to ("C" to Color(0xFFE53935)), "Ambulance" to ("A" to Color(0xFFD50000)),
    "Fire station" to ("FD" to Color(0xFFBF360C)), "Police" to ("PD" to Color(0xFF283593)),
    "Ranger station" to ("R" to Color(0xFF33691E)), "Vet" to ("V" to Color(0xFF6A1B9A)),
    "Hardware" to ("T" to Color(0xFF455A64)), "Vehicle repair" to ("M" to Color(0xFF37474F)),
    "Outdoor gear" to ("O" to Color(0xFF00695C)), "Campground" to ("▲" to Color(0xFF795548)),
)

/**
 * Loads and keeps what the map draws — tile images and line-layer cells —
 * off the main thread; [version] changes whenever something new is ready so
 * the map redraws. Only what is on screen is ever read from a pack.
 */
private class MapData(private val scope: CoroutineScope) {
    val version = mutableIntStateOf(0)
    // Sized in bytes (a quarter of the app's memory limit, about 500 tiles on the S24+), and each frame may ask for
    // only as many tiles as fit, so a busy view settles instead of evicting its own tiles (TileCache explains).
    private val images = TileCache<ImageBitmap>(
        Runtime.getRuntime().maxMemory() / 4, Geo.TILE.toLong() * Geo.TILE * 4,
    ) { it.width.toLong() * it.height * 4 }
    private val cells = TileCache<List<MapPack.Feature>>(60, 1) { 1 } // counted, not sized: 60 cells as before
    private val loading = HashSet<String>()
    private val absent = HashSet<String>()

    /** Call at the start of each draw: the per-frame tile budget starts again. */
    fun beginFrame() { images.beginFrame(); cells.beginFrame() }

    private fun <T : Any> fetch(key: String, cache: TileCache<T>, load: () -> T?): T? {
        cache.get(key)?.let { return it }
        if (key in absent || !cache.mayLoad(key) || !loading.add(key)) return null
        scope.launch {
            val v = withContext(Dispatchers.Default) { runCatching { load() }.getOrNull() }
            loading.remove(key)
            if (v != null) cache.put(key, v) else absent.add(key)
            version.intValue++
        }
        return null
    }

    fun image(pack: MapPack, kind: String, z: Int, x: Int, y: Int): ImageBitmap? =
        fetch("${pack.name}/$kind/$z/$x/$y", images) { render(pack, kind, z, x, y) }

    /** True once a tile is known not to exist in that pack (for example, no elevation there). */
    fun missing(pack: MapPack, kind: String, z: Int, x: Int, y: Int): Boolean = "${pack.name}/$kind/$z/$x/$y" in absent

    fun cell(pack: MapPack, id: String, x: Int, y: Int): List<MapPack.Feature>? =
        fetch("${pack.name}/$id/$x/$y", cells) { pack.cell(id, x, y) }

    private fun render(pack: MapPack, kind: String, z: Int, x: Int, y: Int): ImageBitmap? {
        if (kind == SLOPE || kind == SHADE || kind.startsWith(SUN)) {
            // "sun@azimuth,elevation" carries its settings.
            val arg = kind.substringAfter('@', "").split(',').mapNotNull { it.toDoubleOrNull() }
            // The tile and its neighbours, so slopes are right across tile edges.
            val dem = pack.demTiles(x - 1, y - 1, x + 1, y + 1) ?: return null
            val ox = x * Geo.TILE - dem.x0; val oy = y * Geo.TILE - dem.y0
            if (z != dem.zoom || ox < 0 || oy < 0 || ox + Geo.TILE > dem.w || oy + Geo.TILE > dem.h) return null
            val px = IntArray(Geo.TILE * Geo.TILE)
            for (j in 0 until Geo.TILE) for (i in 0 until Geo.TILE) {
                px[j * Geo.TILE + i] = if (kind == SLOPE) Dem.slopeColor(dem.slopeDeg(ox + i, oy + j)) else if (kind.startsWith(SUN)) {
                    // Shade as a blue-grey veil; sunlit ground is left as the map shows it.
                    if (dem.shaded(ox + i, oy + j, arg[0], arg[1])) 0x73101C40 else 0
                } else {
                    // Dark where the hill faces away from the light, clear where it is lit.
                    val s = dem.hillshade(ox + i, oy + j)
                    ((0.75f - s).coerceIn(0f, 0.75f) * 255 * 0.9f).toInt() shl 24
                }
            }
            return Bitmap.createBitmap(px, Geo.TILE, Geo.TILE, Bitmap.Config.ARGB_8888).asImageBitmap()
        }
        val data = pack.tile(kind, z, x, y) ?: return null
        return BitmapFactory.decodeByteArray(data, 0, data.size)?.asImageBitmap()
    }
}

private class Picked(val lat: Double, val lon: Double, val elevation: Float?, val name: String = "", val detail: String = "", val pinId: Long? = null)

@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun MapView(store: MapPacks, packs: List<MapPack>, modifier: Modifier) {
    val ctx = LocalContext.current
    val scope = rememberCoroutineScope()
    val density = LocalDensity.current.density
    val text = rememberTextMeasurer()
    val data = remember(packs) { MapData(scope) }
    val prefs = remember { ctx.getSharedPreferences("map", android.content.Context.MODE_PRIVATE) }

    // Position and team.
    val location = remember { LocationSource.get(ctx) }
    val gps = rememberGpsReading(location)
    val fix = gps.fix
    // Precise and approximate together (Android 12+ drops a request for precise alone); Phone settings once turned down.
    val askGps = rememberLocationAsk(onGranted = location::start)
    val link = remember { LinkClient.get(ctx) }
    val contacts by link.contacts.collectAsState()
    val takDrawings by link.drawings.collectAsState()
    val takAlerts by link.alerts.collectAsState()
    val takCasevacs by link.casevacs.collectAsState()

    // What the packs cover together.
    val west = packs.minOf { it.west }; val east = packs.maxOf { it.east }
    val south = packs.minOf { it.south }; val north = packs.maxOf { it.north }
    val minZoom = (packs.minOf { it.topo?.minZoom ?: 9 } - 1).toDouble()
    val maxZoom = (packs.maxOf { it.topo?.maxZoom ?: 13 } + 2).toDouble()

    // View: centre as world fractions, and zoom (fractional). Opens on this phone if it is on
    // the map, otherwise on the most detailed map there is.
    val home = remember(packs) {
        val f = fix
        if (f != null && store.covers(f.lat, f.lon)) Triple(Geo.x(f.lon), Geo.y(f.lat), 13.0) else packs.last().let { p ->
            Triple((Geo.x(p.west) + Geo.x(p.east)) / 2, (Geo.y(p.north) + Geo.y(p.south)) / 2, ((p.topo?.maxZoom ?: 13) - 3).toDouble())
        }
    }
    var cx by rememberSaveable { mutableStateOf(home.first) }
    var cy by rememberSaveable { mutableStateOf(home.second) }
    var zoom by rememberSaveable { mutableStateOf(home.third.coerceIn(minZoom, maxZoom)) }

    // Layers on/off (remembered between starts).
    val allLayers = remember(packs) {
        buildList {
            if (packs.any { it.sat != null }) add(SAT to "Satellite")
            if (packs.any { it.land != null }) add("land" to "Public land")
            // Motor trails have no switch of their own: they show with Trails, in their own colour.
            val lines = packs.flatMap { it.layers }.distinctBy { it.id }.filterNot { it.id == MOTO || it.id in EXTRAS }
            lines.forEach { add(it.id to it.title) }
            if (lines.none { it.id == TRAILS } && packs.any { p -> p.layers.any { it.id == MOTO } }) add(TRAILS to "Trails")
            if (packs.any { it.elevZoom != null }) { add(SLOPE to "Steepness"); add(SHADE to "Shaded relief") }
            add(GRID to "Military grid (MGRS)")
            add("team" to "Team (TAK units, markers, routes and shapes)")
            // Extras: there when wanted, off until then.
            if (packs.any { it.elevZoom != null }) add(SUN to "Sun and shade")
            packs.flatMap { it.layers }.distinctBy { it.id }.filter { it.id in EXTRAS }.forEach { add(it.id to it.title) }
        }
    }
    /** The layers to draw for one switch: Trails also draws motor trails. */
    fun drawn(id: String): List<String> = if (id == TRAILS) listOf(MOTO, TRAILS) else listOf(id)
    var on by remember(packs) {
        mutableStateOf(allLayers.map { it.first }.filter { prefs.getBoolean("layer_$it", it in setOf("roads", TRAILS, "team", "places", SHADE)) }.toSet())
    }
    var showLayers by remember { mutableStateOf(false) }

    // Sun and shade: a time today on this phone's clock, in half hours.
    var sunMinutes by remember {
        mutableStateOf(java.util.Calendar.getInstance().let { it.get(java.util.Calendar.HOUR_OF_DAY) * 60 + it.get(java.util.Calendar.MINUTE) } / 30 * 30)
    }
    val sunAt = remember(sunMinutes, (cx * 200).toInt(), (cy * 200).toInt()) {
        val cal = java.util.Calendar.getInstance().apply {
            set(java.util.Calendar.HOUR_OF_DAY, sunMinutes / 60); set(java.util.Calendar.MINUTE, sunMinutes % 60); set(java.util.Calendar.SECOND, 0)
        }
        com.bastion.terminal.map.Sun.position(cal.timeInMillis, Geo.lat(cy), Geo.lon(cx))
    }
    // Routing.
    var picked by remember { mutableStateOf<Picked?>(null) }
    // The route and turn-by-turn live in RouteSession so they carry on while another tab is open.
    val rs = remember { RouteSession.get(ctx) }
    var start by rs::start
    var dest by rs::dest
    var destName by rs::destName
    var route by rs::route
    var routeNote by rs::routeNote
    var locatingMe by remember { mutableStateOf(false) }
    var showGoTo by remember { mutableStateOf(false) }
    val pinStore = remember { com.bastion.terminal.map.Pins.get(ctx) }
    val pins by pinStore.pins.collectAsState()
    var pinName by remember { mutableStateOf("") }
    var sharePin by remember { mutableStateOf<String?>(null) }
    var nearKind by remember { mutableStateOf("") }
    var nearList by remember { mutableStateOf<List<MapPacks.Place>?>(null) }
    var showLegs by rememberSaveable { mutableStateOf(false) }
    // The retrace trail (Home → Trail), drawn in orange; stretches with no GPS fix dashed.
    val trail by remember { com.bastion.terminal.nav.TrailSession.get(ctx) }.state.collectAsState()
    // Back closes the route steps first, then leaves Map (screen tour 12-01: Back left Map with the steps open).
    BackHandler(enabled = showLegs) { showLegs = false }
    var drive by rs::drive
    var vehicle by rs::vehicle
    val drives = rs.drives
    var chosen by rs::chosen
    val blockedAt = rs.blockedAt
    val navigating = rs.navigating
    val voiceOn = rs.voiceOn
    val navState = rs.navState
    LaunchedEffect(rs.planned) { showLegs = false }

    fun bearingText(a: Pair<Double, Double>, b: Pair<Double, Double>): String {
        val d = Cot.distanceMeters(a.first, a.second, b.first, b.second)
        val brg = Nav.bearingDeg(a.first, a.second, b.first, b.second)
        return "${Nav.distanceText(d)} at ${String.format(Locale.US, "%03d", brg)}° ${Nav.compass(brg)}"
    }

    fun plan() = rs.plan()

    LaunchedEffect(locatingMe, fix) {
        if (!locatingMe || fix == null) return@LaunchedEffect
        locatingMe = false
        if (store.covers(fix.lat, fix.lon)) {
            cx = Geo.x(fix.lon); cy = Geo.y(fix.lat)
            if (zoom < 14) zoom = 14.0.coerceAtMost(maxZoom)
        } else routeNote = "You are off the maps on this phone."
    }
    LaunchedEffect(rs.waitingForStart, navigating, fix) {
        if (rs.waitingForStart && !navigating && fix != null) plan()
    }

    // While navigating, the map follows the phone.
    LaunchedEffect(navState) {
        val f = fix ?: return@LaunchedEffect
        if (navigating) { cx = Geo.x(f.lon); cy = Geo.y(f.lat); if (zoom < 14) zoom = 15.0.coerceAtMost(maxZoom) }
    }

    Box(modifier.fillMaxSize().background(Color(0xFFDDE3DA))) {
        Canvas(
            Modifier.fillMaxSize().clipToBounds()
                .pointerInput(packs) {
                    detectTransformGestures { centroid, pan, gestureZoom, _ ->
                        val s0 = Geo.TILE * 2.0.pow(zoom) * density
                        // Keep the point under the fingers where it is while zooming.
                        val wx = cx + (centroid.x - size.width / 2) / s0
                        val wy = cy + (centroid.y - size.height / 2) / s0
                        zoom = (zoom + ln(gestureZoom.toDouble()) / ln(2.0)).coerceIn(minZoom, maxZoom)
                        val s1 = Geo.TILE * 2.0.pow(zoom) * density
                        cx = (wx - (centroid.x + pan.x - size.width / 2) / s1).coerceIn(Geo.x(west), Geo.x(east))
                        cy = (wy - (centroid.y + pan.y - size.height / 2) / s1).coerceIn(Geo.y(north), Geo.y(south))
                    }
                }
                .pointerInput(packs) {
                    detectTapGestures(onTap = { at ->
                        // A tap on a pin or a place marker says what it is.
                        val s = Geo.TILE * 2.0.pow(zoom) * density
                        val wx = cx + (at.x - size.width / 2) / s; val wy = cy + (at.y - size.height / 2) / s
                        val reach = 22 * density / s
                        pins.minByOrNull { p -> (Geo.x(p.lon) - wx).let { it * it } + (Geo.y(p.lat) - wy).let { it * it } }
                            ?.takeIf { p -> (Geo.x(p.lon) - wx).let { it * it } + (Geo.y(p.lat) - wy).let { it * it } < reach * reach }
                            ?.let { p ->
                                picked = Picked(p.lat, p.lon, null, p.name, if (p.from.isBlank()) "Your pin" else "Pin from ${p.from}", p.id)
                                return@detectTapGestures
                            }
                        if ("places" !in on) return@detectTapGestures
                        var hit: MapPack.Feature? = null; var best = reach * reach
                        for (p in packs) {
                            val info = p.layers.firstOrNull { it.point && it.grid != null } ?: continue
                            if (zoom < info.grid!! + 0.5) continue
                            val k = Geo.tilesAcross(info.grid)
                            for (f in data.cell(p, info.id, floor(wx * k).toInt(), floor(wy * k).toInt()).orEmpty()) {
                                val d = (f.xy[0] - wx) * (f.xy[0] - wx) + (f.xy[1] - wy) * (f.xy[1] - wy)
                                if (d < best) { best = d; hit = f }
                            }
                        }
                        hit?.let { f ->
                            val lat = Geo.lat(f.xy[1]); val lon = Geo.lon(f.xy[0])
                            picked = Picked(lat, lon, null, f.name.ifBlank { f.cat }, listOf(f.cat, f.detail).filter { it.isNotBlank() }.joinToString(" · "))
                        }
                    }, onLongPress = { at ->
                        val s = Geo.TILE * 2.0.pow(zoom) * density
                        val lat = Geo.lat(cy + (at.y - size.height / 2) / s)
                        val lon = Geo.lon(cx + (at.x - size.width / 2) / s)
                        picked = Picked(lat, lon, null)
                        scope.launch { val e = store.elevation(lat, lon); picked?.let { if (it.lat == lat) picked = Picked(lat, lon, e) } }
                    })
                },
        ) {
            data.version.intValue // redraw when a tile or layer cell arrives
            data.beginFrame()
            val s = Geo.TILE * 2.0.pow(zoom) * density
            fun sx(x: Double) = ((x - cx) * s + size.width / 2).toFloat()
            fun sy(y: Double) = ((y - cy) * s + size.height / 2).toFloat()
            // The view in world fractions.
            val vx0 = cx - size.width / 2 / s; val vx1 = cx + size.width / 2 / s
            val vy0 = cy - size.height / 2 / s; val vy1 = cy + size.height / 2 / s
            fun onScreen(p: MapPack) = Geo.x(p.east) >= vx0 && Geo.x(p.west) <= vx1 && Geo.y(p.south) >= vy0 && Geo.y(p.north) <= vy1
            // The tile level whose pixels are closest to the screen's.
            val want = floor(zoom + ln(density.toDouble()) / ln(2.0) + 0.3).toInt()

            fun tile(img: ImageBitmap, n: Int, tx: Int, ty: Int, alpha: Float, smooth: Boolean) {
                val tilePx = s / n
                drawImage(
                    img,
                    dstOffset = IntOffset(floor(sx(tx.toDouble() / n)).toInt(), floor(sy(ty.toDouble() / n)).toInt()),
                    dstSize = IntSize(ceil(tilePx).toInt() + 1, ceil(tilePx).toInt() + 1),
                    alpha = alpha,
                    filterQuality = if (smooth) FilterQuality.Low else FilterQuality.None,
                )
            }

            fun raster(pack: MapPack, kind: String, minZ: Int, maxZ: Int, alpha: Float, smooth: Boolean) {
                if (want < minZ - 2) return // far too zoomed out for this pack: a coarser one covers it
                val z = want.coerceIn(minZ, maxZ)
                val n = Geo.tilesAcross(z)
                // Only the tiles this pack has: inside its own bounds.
                val x0 = maxOf(floor(vx0 * n).toInt(), Geo.tileX(pack.west, z)); val x1 = minOf(floor(vx1 * n).toInt(), Geo.tileX(pack.east, z))
                val y0 = maxOf(floor(vy0 * n).toInt(), Geo.tileY(pack.north, z)); val y1 = minOf(floor(vy1 * n).toInt(), Geo.tileY(pack.south, z))
                if (x0 > x1 || y0 > y1 || (x1 - x0 + 1).toLong() * (y1 - y0 + 1) > 300) return
                for (ty in y0..y1) for (tx in x0..x1) data.image(pack, kind, z, tx, ty)?.let { tile(it, n, tx, ty, alpha, smooth) }
            }

            // A computed layer at elevation level ez: each tile takes its own pack (ElevationSource), so neighbouring
            // packs join without a seam and an overlap is never shaded twice.
            fun computed(kind: String, ez: Int, from: List<MapPack>, alpha: Float, smooth: Boolean) {
                val n = Geo.tilesAcross(ez)
                val x0 = floor(vx0 * n).toInt(); val x1 = floor(vx1 * n).toInt()
                val y0 = floor(vy0 * n).toInt(); val y1 = floor(vy1 * n).toInt()
                if ((x1 - x0 + 1).toLong() * (y1 - y0 + 1) > 300) return
                for (ty in y0..y1) for (tx in x0..x1) {
                    val order = ElevationSource.order(
                        from, { doubleArrayOf(it.west, it.south, it.east, it.north) }, { it.areaKm2 },
                        Geo.lon(tx.toDouble() / n), Geo.lat((ty + 1.0) / n), Geo.lon((tx + 1.0) / n), Geo.lat(ty.toDouble() / n),
                    )
                    for (p in order) {
                        if (data.missing(p, kind, ez, tx, ty)) continue // no elevation for this tile there: try the next
                        data.image(p, kind, ez, tx, ty)?.let { tile(it, n, tx, ty, alpha, smooth) }
                        break
                    }
                }
            }

            // Packs are ordered coarsest first, so detailed maps are drawn over coarse ones.
            val visible = packs.filter(::onScreen)
            visible.forEach { p -> p.topo?.let { raster(p, "topo", it.minZoom, it.maxZoom, 1f, true) } }
            // Satellite imagery replaces the drawn map where a pack has it; lines, places and the grid still go on top.
            if (SAT in on) visible.forEach { p -> p.sat?.let { raster(p, SAT, it.minZoom, it.maxZoom, 1f, true) } }
            // Computed layers use the elevation level of the most detailed pack at the centre, from every pack at that
            // level (one pack per tile, so no double shading).
            val withElev = visible.filter { it.elevZoom != null }
            val here = withElev.filter { it.contains(Geo.lat(cy), Geo.lon(cx)) }.maxByOrNull { it.elevZoom!! * 1000.0 - it.areaKm2 / 1e7 }
            val levels = if (here != null) listOf(here.elevZoom!!) else withElev.map { it.elevZoom!! }.distinct()
            for (ez in levels) {
                val from = withElev.filter { it.elevZoom == ez }
                if (SHADE in on && want >= ez - 2) computed(SHADE, ez, from, 1f, true)
                if (SLOPE in on && want >= ez - 1) computed(SLOPE, ez, from, 0.6f, false)
                if (SUN in on && want >= ez - 1 && sunAt.elevation > 0) {
                    computed("$SUN@${sunAt.azimuth.roundToInt()},${sunAt.elevation.roundToInt()}", ez, from, 1f, true)
                }
            }
            if ("land" in on) visible.forEach { p -> p.land?.let { raster(p, "land", it.minZoom, it.maxZoom, 0.45f, true) } }

            // Line and area layers, read cell by cell as they come into view.
            for (id in allLayers.filter { it.first in on }.flatMap { drawn(it.first) }) {
                if (id == "places") {
                    // Dots when zoomed out, lettered markers closer in, names closest.
                    val seen = HashSet<Long>()
                    for (p in visible) {
                        val info = p.layers.firstOrNull { it.id == id && it.point && it.grid != null } ?: continue
                        if (zoom < info.grid!! + 0.5) continue
                        val k = Geo.tilesAcross(info.grid)
                        val c0 = floor(vx0 * k).toInt(); val c1 = floor(vx1 * k).toInt()
                        val r0 = floor(vy0 * k).toInt(); val r1 = floor(vy1 * k).toInt()
                        if ((c1 - c0 + 1) * (r1 - r0 + 1) > 16) continue
                        for (c in c0..c1) for (r in r0..r1) for (f in data.cell(p, id, c, r).orEmpty()) {
                            if (f.minX < vx0 || f.minX > vx1 || f.minY < vy0 || f.minY > vy1) continue
                            val x = sx(f.xy[0]); val y = sy(f.xy[1])
                            if (!seen.add((x / (4 * density)).toLong() * 100_000 + (y / (4 * density)).toLong())) continue // same place from two maps
                            val (letter, color) = PLACE_MARKS[f.cat] ?: ("•" to Color.DarkGray)
                            if (zoom < 11.5) {
                                // Zoomed out over a town every shop would bury the map: only what matters in a hurry.
                                if (f.cat !in FAR_KINDS) continue
                                drawCircle(Color.White, 4f * density, Offset(x, y)); drawCircle(color, 3f * density, Offset(x, y))
                            }
                            else {
                                marker(text, x, y, color, letter, density)
                                if (zoom >= 13.5 && f.name.isNotBlank()) label(text, f.name, x + 12 * density, y - 8 * density)
                            }
                        }
                    }
                    continue
                }
                val st = STYLES[id] ?: continue
                if (id == "water" && zoom < 12.5) continue // too dense to read when zoomed out
                val path = Path()
                var area = false
                for (p in visible) {
                    val info = p.layers.firstOrNull { it.id == id } ?: continue
                    area = info.area
                    val lists = if (info.grid == null) listOfNotNull(data.cell(p, id, 0, 0)) else {
                        if (zoom < info.grid + 0.5) continue // a line layer over a whole region is unreadable and slow
                        val k = Geo.tilesAcross(info.grid)
                        val c0 = maxOf(floor(vx0 * k).toInt(), Geo.tileX(p.west, info.grid)); val c1 = minOf(floor(vx1 * k).toInt(), Geo.tileX(p.east, info.grid))
                        val r0 = maxOf(floor(vy0 * k).toInt(), Geo.tileY(p.north, info.grid)); val r1 = minOf(floor(vy1 * k).toInt(), Geo.tileY(p.south, info.grid))
                        if (c0 > c1 || r0 > r1 || (c1 - c0 + 1) * (r1 - r0 + 1) > 16) continue
                        (c0..c1).flatMap { c -> (r0..r1).mapNotNull { r -> data.cell(p, id, c, r) } }
                    }
                    for (list in lists) for (f in list) {
                        if (f.maxX < vx0 || f.minX > vx1 || f.maxY < vy0 || f.minY > vy1) continue
                        val xy = f.xy
                        path.moveTo(sx(xy[0]), sy(xy[1]))
                        var i = 2
                        while (i + 1 < xy.size) { path.lineTo(sx(xy[i]), sy(xy[i + 1])); i += 2 }
                        if (info.area) path.close()
                    }
                }
                if (area) st.fill?.let { drawPath(path, it) }
                drawPath(
                    path, st.color,
                    style = Stroke(
                        width = st.width * density,
                        pathEffect = if (st.dash) PathEffect.dashPathEffect(floatArrayOf(8f * density, 5f * density)) else null,
                    ),
                )
                if (id == "military" && zoom >= 8.5) {
                    // One name per area, in the middle of its outline.
                    val boxes = LinkedHashMap<String, DoubleArray>()
                    for (p in visible) for (f in data.cell(p, id, 0, 0).orEmpty()) {
                        if (f.name.isBlank() || p.layers.none { it.id == id }) continue
                        val b = boxes.getOrPut(f.name) { doubleArrayOf(f.minX, f.maxX, f.minY, f.maxY) }
                        if (f.minX < b[0]) b[0] = f.minX; if (f.maxX > b[1]) b[1] = f.maxX
                        if (f.minY < b[2]) b[2] = f.minY; if (f.maxY > b[3]) b[3] = f.maxY
                    }
                    boxes.forEach { (name, b) -> label(text, name, sx((b[0] + b[1]) / 2) - name.length * 3.2f * density, sy((b[2] + b[3]) / 2)) }
                }
            }

            // Military grid for the UTM zone at the middle of the screen: lines every 1, 10 or 100 km.
            if (GRID in on) {
                val zn = Mgrs.zone(Geo.lon(cx))
                val step = when { zoom >= 12.5 -> 1_000.0; zoom >= 9.0 -> 10_000.0; else -> 100_000.0 }
                val corners = listOf(vx0 to vy0, vx1 to vy0, vx0 to vy1, vx1 to vy1).map { (x, y) -> Mgrs.toUtm(Geo.lat(y), Geo.lon(x), zn) }
                val e0 = floor(corners.minOf { it.easting } / step) * step; val e1 = corners.maxOf { it.easting }
                val n0 = floor(corners.minOf { it.northing } / step) * step; val n1 = corners.maxOf { it.northing }
                if ((e1 - e0) / step <= 60 && (n1 - n0) / step <= 60) {
                    val ink = Color(0xCC1A237E)
                    fun pt(e: Double, n: Double): Offset {
                        val (la, lo) = Mgrs.toLatLon(zn, e, n)
                        return Offset(sx(Geo.x(lo)), sy(Geo.y(la)))
                    }
                    fun figures(v: Double) = String.format(Locale.US, "%02d", (v / 1000).toInt() % 100)
                    fun weight(v: Double) = (if (v % (step * 10) == 0.0) 1.8f else 0.9f) * density
                    var e = e0
                    while (e <= e1) {
                        val a = pt(e, n0); val b = pt(e, n1 + step)
                        drawLine(ink, a, b, strokeWidth = weight(e))
                        val yAt = size.height - 64 * density
                        val f = (yAt - a.y) / (b.y - a.y)
                        if (step < 100_000 && f in 0f..1f) label(text, figures(e), a.x + (b.x - a.x) * f + 2 * density, yAt)
                        e += step
                    }
                    var n = n0
                    while (n <= n1) {
                        val a = pt(e0, n); val b = pt(e1 + step, n)
                        drawLine(ink, a, b, strokeWidth = weight(n))
                        val xAt = 4 * density
                        val f = (xAt - a.x) / (b.x - a.x)
                        if (step < 100_000 && f in 0f..1f) label(text, figures(n), xAt, a.y + (b.y - a.y) * f - 18 * density)
                        n += step
                    }
                    // The zone and 100 km square the figures belong to.
                    label(text, Mgrs.format(Geo.lat(cy), Geo.lon(cx), 0).trim() + " · lines every " + (if (step >= 1000) "${(step / 1000).toInt()} km" else "") , 44 * density, 8 * density)
                }
            }

            // Route.
            route?.let { r ->
                val p = Path()
                r.path.forEachIndexed { i, pt ->
                    val x = sx(Geo.x(pt.lon)); val y = sy(Geo.y(pt.lat))
                    if (i == 0) p.moveTo(x, y) else p.lineTo(x, y)
                }
                drawPath(p, Color.White, style = Stroke(width = 7f * density))
                drawPath(p, Color(0xFF0D47A1), style = Stroke(width = 4f * density))
                r.legs.forEachIndexed { i, leg ->
                    if (i > 0) marker(text, sx(Geo.x(leg.from.lon)), sy(Geo.y(leg.from.lat)), Color(0xFF0D47A1), "$i", density)
                }
            }
            // Retrace trail.
            for (i in 1 until trail.points.size) {
                val a = trail.points[i - 1]; val b = trail.points[i]
                drawLine(
                    Color(0xFFE65100), Offset(sx(Geo.x(a.lon)), sy(Geo.y(a.lat))), Offset(sx(Geo.x(b.lon)), sy(Geo.y(b.lat))),
                    strokeWidth = 4f * density,
                    pathEffect = if (b.gapBefore) PathEffect.dashPathEffect(floatArrayOf(10f * density, 6f * density)) else null,
                )
            }
            // Driving routes: the others thin and grey under the chosen one.
            drives.forEachIndexed { i, r ->
                if (i == chosen) return@forEachIndexed
                val p = Path()
                r.points.forEachIndexed { k, (la, lo) -> val x = sx(Geo.x(lo)); val y = sy(Geo.y(la)); if (k == 0) p.moveTo(x, y) else p.lineTo(x, y) }
                drawPath(p, Color.White, style = Stroke(width = 6f * density))
                drawPath(p, Color(0xFF757575), style = Stroke(width = 3.5f * density, pathEffect = PathEffect.dashPathEffect(floatArrayOf(10f * density, 6f * density))))
            }
            drives.getOrNull(chosen)?.let { r ->
                val p = Path()
                r.points.forEachIndexed { k, (la, lo) -> val x = sx(Geo.x(lo)); val y = sy(Geo.y(la)); if (k == 0) p.moveTo(x, y) else p.lineTo(x, y) }
                drawPath(p, Color.White, style = Stroke(width = 8f * density))
                drawPath(p, Color(0xFF6A1B9A), style = Stroke(width = 5f * density))
            }
            blockedAt.forEach { (la, lo) -> marker(text, sx(Geo.x(lo)), sy(Geo.y(la)), Color(0xFFB71C1C), "⛔", density) }
            // Pins.
            pins.forEach { p ->
                val x = sx(Geo.x(p.lon)); val y = sy(Geo.y(p.lat))
                if (x < -40 || y < -40 || x > size.width + 40 || y > size.height + 40) return@forEach
                marker(text, x, y, Color(0xFFF57F17), "★", density)
                if (zoom >= 10.5) label(text, p.name, x + 12 * density, y - 8 * density)
            }
            start?.let { (la, lo) -> marker(text, sx(Geo.x(lo)), sy(Geo.y(la)), Color(0xFF2E7D32), "S", density) }
            dest?.let { (la, lo) -> marker(text, sx(Geo.x(lo)), sy(Geo.y(la)), Color(0xFFC62828), "X", density) }

            // Ground metres per screen pixel here.
            val mpp = Geo.metersPerPixel(Geo.lat(cy), 0) * Geo.TILE / s

            // The TAK picture: routes, shapes, units and markers; alerts and CASEVAC sites always (they are emergencies).
            drawTakPicture(
                text, density, zoom, System.currentTimeMillis(), mpp,
                contacts = if ("team" in on) contacts else emptyList(),
                drawings = if ("team" in on) takDrawings else emptyList(),
                alerts = takAlerts, casevacs = takCasevacs,
                at = { la, lo -> Offset(sx(Geo.x(lo)), sy(Geo.y(la))) },
                marker = { x, y, c, g -> marker(text, x, y, c, g, density) },
                label = { str, x, y -> label(text, str, x, y) },
            )

            // This phone.
            fix?.let { f ->
                val x = sx(Geo.x(f.lon)); val y = sy(Geo.y(f.lat))
                f.accuracyM?.let { acc ->
                    val r = (acc / mpp).toFloat()
                    if (r > 9 * density) drawCircle(Color(0x332962FF), r, Offset(x, y))
                }
                drawCircle(Color.White, 9f * density, Offset(x, y))
                drawCircle(Color(0xFF2962FF), 6.5f * density, Offset(x, y))
            }

            // Scale bar, bottom left.
            val nice = listOf(50, 100, 200, 500, 1000, 2000, 5000, 10000, 20000, 50000, 100000, 200000, 500000)
                .lastOrNull { it / mpp <= size.width * 0.3 } ?: 50
            val barPx = (nice / mpp).toFloat()
            val by = size.height - 14 * density; val bx = 12 * density
            drawLine(Color.White, Offset(bx, by), Offset(bx + barPx, by), strokeWidth = 5f * density)
            drawLine(Color.Black, Offset(bx, by), Offset(bx + barPx, by), strokeWidth = 2.5f * density)
            label(text, if (nice >= 1000) "${nice / 1000} km" else "$nice m", bx, by - 20 * density)
        }

        // Buttons, top right.
        Column(Modifier.align(Alignment.TopEnd).padding(8.dp), verticalArrangement = Arrangement.spacedBy(6.dp), horizontalAlignment = Alignment.End) {
            FilledTonalButton(onClick = { showLayers = true }) { Text("Layers") }
            FilledTonalButton(onClick = { showGoTo = true }) { Text("Go to") }
            FilledTonalButton(onClick = {
                location.start()
                val now = location.reading.value
                val f = now.fix
                when {
                    f != null && store.covers(f.lat, f.lon) -> {
                        cx = Geo.x(f.lon); cy = Geo.y(f.lat)
                        if (zoom < 14) zoom = 14.0.coerceAtMost(maxZoom)
                    }
                    f != null -> routeNote = "You are off the maps on this phone."
                    else -> {
                        locatingMe = true
                        if (now.status == GpsReading.Status.NO_PERMISSION) askGps.ask()
                    }
                }
            }) { Text("Me") }
            Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                FilledTonalButton(onClick = { zoom = (zoom - 1).coerceAtLeast(minZoom) }, modifier = Modifier.size(48.dp), contentPadding = PaddingValues(0.dp)) { Text("−") }
                FilledTonalButton(onClick = { zoom = (zoom + 1).coerceAtMost(maxZoom) }, modifier = Modifier.size(48.dp), contentPadding = PaddingValues(0.dp)) { Text("+") }
            }
        }

        // Turn-by-turn: big next instruction on top, what is left and two large buttons at the bottom.
        if (navigating) {
            val s = navState.takeIf { fix != null }
            Card(
                Modifier.align(Alignment.TopCenter).fillMaxWidth().padding(8.dp),
                colors = androidx.compose.material3.CardDefaults.cardColors(containerColor = Color(0xFF1B5E20), contentColor = Color.White),
            ) {
                Row(Modifier.padding(14.dp), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(14.dp)) {
                    Text(s?.let { Guidance.arrow(it.next.turn) } ?: "…", fontSize = 56.sp, fontWeight = FontWeight.Bold)
                    Column {
                        when {
                            s != null -> {
                                Text(RoadGraph.miles(s.toNext), fontSize = 30.sp, fontWeight = FontWeight.Bold)
                                Text(Guidance.instruction(s.next), fontSize = 20.sp)
                            }
                            fix == null -> MapGpsNotice(gps, askGps)
                            routeNote.isBlank() -> GpsNotice(GpsReading.Status.WAITING)
                            else -> {
                                Text("No directions", fontSize = 30.sp, fontWeight = FontWeight.Bold)
                                Text(routeNote, fontSize = 20.sp)
                            }
                        }
                    }
                }
            }
            Card(Modifier.align(Alignment.BottomCenter).fillMaxWidth().padding(start = 8.dp, end = 8.dp, bottom = 34.dp)) {
                Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    s?.let {
                        val eta = java.util.Calendar.getInstance().apply { add(java.util.Calendar.SECOND, it.remainingSeconds.toInt()) }
                        Text(
                            "${RoadGraph.miles(it.remaining)} · ${RoadGraph.timeText(it.remainingSeconds)} · arrive " +
                                String.format(Locale.US, "%d:%02d", eta.get(java.util.Calendar.HOUR).let { h -> if (h == 0) 12 else h }, eta.get(java.util.Calendar.MINUTE)),
                            style = MaterialTheme.typography.titleMedium,
                        )
                        if (it.offRoute > 60) Text("Off the route — rerouting if you keep going.", color = MaterialTheme.colorScheme.error)
                    }
                    drives.getOrNull(chosen)?.let { DriveRouteInfo(it) }
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        Button(
                            onClick = { rs.blockAhead() },
                            enabled = fix != null,
                            colors = androidx.compose.material3.ButtonDefaults.buttonColors(containerColor = Color(0xFFB71C1C)),
                            modifier = Modifier.weight(1f).height(56.dp),
                        ) { Text("Blocked ahead", fontSize = 18.sp) }
                        // No offline voice: nothing is spoken (a network voice could send the words out), and it says so below.
                        OutlinedButton(onClick = { rs.toggleVoice() }, enabled = rs.voiceNote.isEmpty(), modifier = Modifier.height(56.dp)) {
                            Text(if (rs.voiceNote.isNotEmpty()) "No voice" else if (voiceOn) "Voice on" else "Voice off")
                        }
                        OutlinedButton(onClick = { rs.endNav() }, modifier = Modifier.height(56.dp)) { Text("End") }
                    }
                    if (rs.voiceNote.isNotEmpty()) {
                        Text(rs.voiceNote, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    }
                }
            }
        }

        // Route card, bottom.
        if (!navigating && (dest != null || routeNote.isNotBlank() || locatingMe)) {
            Card(Modifier.align(Alignment.BottomCenter).fillMaxWidth().padding(start = 8.dp, end = 8.dp, bottom = 34.dp)) {
                Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                    if (dest != null) Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                        FilterChip(selected = !drive, onClick = { if (drive) { drive = false; plan() } }, label = { Text("Walk") })
                        FilterChip(selected = drive, onClick = { if (!drive) { drive = true; plan() } }, label = { Text("Drive") })
                        if (drive) RoadGraph.Vehicle.entries.forEach { v ->
                            FilterChip(selected = vehicle == v, onClick = { if (vehicle != v) { vehicle = v; plan() } }, label = { Text(v.label) })
                        }
                    }
                    if (drive && drives.isNotEmpty()) {
                        Row(Modifier.horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                            drives.forEachIndexed { i, r ->
                                FilterChip(selected = i == chosen, onClick = { chosen = i; showLegs = false },
                                    label = { Text("${i + 1}: ${RoadGraph.timeText(r.seconds)}") })
                            }
                        }
                        val r = drives[chosen.coerceIn(drives.indices)]
                        Text((if (destName.isNotBlank()) "To $destName: " else "Drive: ") + r.summary(), style = MaterialTheme.typography.titleSmall)
                        if (r.offRoadStart > 100 || r.offRoadEnd > 100) Text(
                            "Off road: ${RoadGraph.miles(r.offRoadStart)} to the first road, ${RoadGraph.miles(r.offRoadEnd)} from the last.",
                            style = MaterialTheme.typography.bodySmall,
                        )
                        if (showLegs) Column(Modifier.heightIn(max = 190.dp).verticalScroll(rememberScrollState())) {
                            r.steps.forEachIndexed { i, s -> Text("${i + 1}. ${s.name} — ${RoadGraph.miles(s.meters)}", style = MaterialTheme.typography.bodyMedium) }
                        }
                        DriveRouteInfo(r)
                        Text("Long-press a road and choose \"Road blocked here\" to route around it.",
                            style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    }
                    if (!drive) route?.let { r ->
                        Text((if (destName.isNotBlank()) "To $destName: " else "Route: ") + r.summary(), style = MaterialTheme.typography.titleSmall)
                        if (showLegs) Column(Modifier.heightIn(max = 190.dp).verticalScroll(rememberScrollState())) {
                            r.legs.forEachIndexed { i, leg -> Text(leg.text(i + 1), style = MaterialTheme.typography.bodyMedium) }
                            Text(
                                "Worked out from slope and the trails on this map. It does not know rivers, small cliffs, deadfall, snow, " +
                                    "private land or closures — check the ground.",
                                style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant,
                            )
                        }
                    }
                    if (routeNote.isNotBlank()) Text(routeNote, style = MaterialTheme.typography.bodyMedium)
                    if (locatingMe || rs.waitingForStart) MapGpsNotice(gps, askGps)
                    if (rs.waitingForStart) Text("Long-press the map and choose \"Start here\" to set a start manually.", style = MaterialTheme.typography.bodySmall)
                    Row(Modifier.horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        if ((!drive && route != null) || (drive && drives.isNotEmpty())) TextButton(onClick = { showLegs = !showLegs }) { Text(if (showLegs) "Hide steps" else "Show steps") }
                        if (drive && drives.isNotEmpty() && fix != null) Button(onClick = {
                            rs.startNav()
                            if (zoom < 15) zoom = 15.0.coerceAtMost(maxZoom)
                        }) { Text("Go") }
                        if (drive && dest != null && fix != null) TextButton(onClick = { start = null; plan() }) { Text("Reroute from me") }
                        if (blockedAt.isNotEmpty()) TextButton(onClick = { blockedAt.clear(); plan() }) { Text("Unblock (${blockedAt.size})") }
                        TextButton(onClick = { locatingMe = false; rs.clear() }) { Text("Clear") }
                    }
                }
            }
        }
    }

    picked?.let { p ->
        AlertDialog(
            onDismissRequest = { picked = null },
            title = { Text(p.name.ifBlank { String.format(Locale.US, "%.5f, %.5f", p.lat, p.lon) }) },
            text = {
                Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
                    if (p.name.isNotBlank()) {
                        if (p.detail.isNotBlank()) Text(p.detail)
                        Text(String.format(Locale.US, "%.5f, %.5f", p.lat, p.lon), style = MaterialTheme.typography.bodySmall)
                    }
                    Mgrs.format(p.lat, p.lon).takeIf { it.isNotBlank() }?.let { Text("Grid $it") }
                    p.elevation?.let { Text("Elevation ${it.roundToInt()} m (${(it * 3.28084f).roundToInt()} ft)") }
                    fix?.let { f -> Text("From you: ${bearingText(f.lat to f.lon, p.lat to p.lon)} (straight line)") }
                    Button(onClick = { dest = p.lat to p.lon; destName = p.name; picked = null; plan() }, Modifier.fillMaxWidth()) { Text("Route to here") }
                    OutlinedButton(onClick = { start = p.lat to p.lon; picked = null; if (dest != null) plan() else routeNote = "Start set. Long-press where you want to go." }, Modifier.fillMaxWidth()) { Text("Start here") }
                    if (store.hasRoads(p.lat, p.lon)) OutlinedButton(onClick = {
                        picked = null
                        scope.launch {
                            val road = store.roadNear(p.lat, p.lon)
                            if (road == null) { routeNote = "No road within 150 m of that spot to block."; return@launch }
                            // The point on the road, not the press: the block closes roads within 50 m of it.
                            blockedAt += road.lat to road.lon
                            if (dest != null) { drive = true; plan() }
                            else routeNote = "Blocked: ${road.name.ifBlank { "unnamed road" }}. Routes will go around it."
                        }
                    }, Modifier.fillMaxWidth()) { Text("Road blocked here") }
                    if (p.pinId != null) {
                        OutlinedButton(onClick = { sharePin = com.bastion.terminal.map.Pins.shareText(p.name, p.lat, p.lon); picked = null }, Modifier.fillMaxWidth()) { Text("Send pin to mesh…") }
                        TextButton(onClick = { pinStore.remove(p.pinId); picked = null }) { Text("Delete pin") }
                    } else {
                        OutlinedTextField(
                            value = pinName, onValueChange = { pinName = it.take(24) }, singleLine = true,
                            label = { Text("Pin name") }, modifier = Modifier.fillMaxWidth(),
                        )
                        OutlinedButton(onClick = {
                            pinStore.add(pinName.ifBlank { p.name.ifBlank { "Pin" } }, p.lat, p.lon); pinName = ""; picked = null
                        }, Modifier.fillMaxWidth()) { Text("Save as pin") }
                    }
                }
            },
            confirmButton = { TextButton(onClick = { picked = null }) { Text("Cancel") } },
        )
    }

    sharePin?.let { line -> MeshComposeDialog(initial = line, onDismiss = { sharePin = null }) }

    if (showLayers) AlertDialog(
        onDismissRequest = { showLayers = false },
        confirmButton = { TextButton(onClick = { showLayers = false }) { Text("Done") } },
        title = { Text("Layers") },
        text = {
            Column(Modifier.verticalScroll(rememberScrollState())) {
                allLayers.forEach { (id, title) ->
                    if (id == allLayers.firstOrNull { it.first == SUN || it.first in EXTRAS }?.first) {
                        Text("Extras", style = MaterialTheme.typography.titleSmall, modifier = Modifier.padding(top = 8.dp))
                    }
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Text(title, Modifier.weight(1f))
                        Switch(checked = id in on, onCheckedChange = { v ->
                            on = if (v) on + id else on - id
                            prefs.edit().putBoolean("layer_$id", v).apply()
                        })
                    }
                    if (id == SUN && SUN in on) Column(Modifier.padding(start = 8.dp, bottom = 4.dp)) {
                        Text(
                            String.format(Locale.US, "%02d:%02d today: ", sunMinutes / 60, sunMinutes % 60) +
                                (if (sunAt.elevation > 0) "sun ${sunAt.elevation.roundToInt()}° up, to the ${Nav.compass(sunAt.azimuth.roundToInt())}. Shade is drawn blue-grey."
                                else "the sun is down."),
                            style = MaterialTheme.typography.bodySmall,
                        )
                        Slider(
                            value = sunMinutes.toFloat(), onValueChange = { sunMinutes = (it / 30).roundToInt() * 30 },
                            valueRange = 0f..1410f, steps = 46,
                        )
                    }
                    if (id == SLOPE && SLOPE in on) Dem.SLOPE_CLASSES.drop(1).forEach { (_, argb, what) ->
                        Row(verticalAlignment = Alignment.CenterVertically, modifier = Modifier.padding(start = 8.dp, bottom = 2.dp)) {
                            Box(Modifier.size(14.dp).background(Color(argb or (0xFF shl 24))))
                            Text("  $what", style = MaterialTheme.typography.bodySmall)
                        }
                    }
                }
                Text("Maps on this phone (${packs.size})", style = MaterialTheme.typography.titleSmall, modifier = Modifier.padding(top = 8.dp))
                packs.asReversed().forEach { p ->
                    TextButton(onClick = {
                        cx = (Geo.x(p.west) + Geo.x(p.east)) / 2; cy = (Geo.y(p.north) + Geo.y(p.south)) / 2
                        zoom = ((p.topo?.maxZoom ?: 13) - 3).toDouble().coerceIn(minZoom, maxZoom); showLayers = false
                    }) { Text("${PackLabel.of(p.name)} — detail to zoom ${p.topo?.maxZoom ?: "-"}, built ${p.built}") }
                }
                Text(
                    packs.map { it.credits }.filter { it.isNotBlank() }.distinct().joinToString(" ") + " Lines (roads, trails) appear when zoomed in.",
                    style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant,
                    modifier = Modifier.padding(top = 4.dp),
                )
            }
        },
    )

    if (showGoTo) {
        val units = contacts.filter { it.hasPosition }
        AlertDialog(
            onDismissRequest = { showGoTo = false },
            confirmButton = { TextButton(onClick = { showGoTo = false }) { Text("Close") } },
            title = { Text("Go to") },
            text = {
                Column(Modifier.verticalScroll(rememberScrollState()), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                    Text("Or long-press anywhere on the map.", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    if (fix == null) MapGpsNotice(gps, askGps)
                    if (packs.any { p -> p.layers.any { it.point } }) {
                        // Nearest place of a kind: from this phone, or from the middle of the map with no GPS.
                        val f = fix
                        val from = if (f != null && store.covers(f.lat, f.lon)) f.lat to f.lon else Geo.lat(cy) to Geo.lon(cx)
                        Text(
                            "Nearest to " + (if (f != null && store.covers(f.lat, f.lon)) "you" else "the middle of the map"),
                            style = MaterialTheme.typography.titleSmall,
                        )
                        FlowRow(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                            MapPack.PLACE_KINDS.forEach { kind ->
                                FilterChip(selected = nearKind == kind, label = { Text(kind) }, onClick = {
                                    nearKind = kind; nearList = null
                                    scope.launch { nearList = store.nearest(from.first, from.second, kind) }
                                })
                            }
                        }
                        if (nearKind.isNotBlank()) nearList.let { list ->
                            if (list == null) Text("Looking…")
                            else if (list.isEmpty()) Text("None on these maps within about 100 km.")
                            else list.forEach { pl ->
                                TextButton(onClick = {
                                    dest = pl.lat to pl.lon; destName = pl.name; showGoTo = false
                                    cx = Geo.x(pl.lon); cy = Geo.y(pl.lat); plan()
                                }) {
                                    Column {
                                        Text(pl.name + " — " + bearingText(from, pl.lat to pl.lon))
                                        if (pl.detail.isNotBlank()) Text(pl.detail, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                                    }
                                }
                            }
                            Text(
                                "From OpenStreetMap as of the map's build date. Shops close and move; distances are straight lines.",
                                style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant,
                            )
                        }
                        Text("Team", style = MaterialTheme.typography.titleSmall)
                    }
                    if (pins.isNotEmpty()) {
                        Text("Pins", style = MaterialTheme.typography.titleSmall)
                        pins.asReversed().forEach { p ->
                            TextButton(onClick = {
                                dest = p.lat to p.lon; destName = p.name; showGoTo = false
                                cx = Geo.x(p.lon); cy = Geo.y(p.lat); plan()
                            }) { Text("★ " + p.name + (if (p.from.isBlank()) "" else "  (from ${p.from})")) }
                        }
                        Text("Team", style = MaterialTheme.typography.titleSmall)
                    }
                    // Team alerts and CASEVAC pickup sites first: going to help is the likeliest trip.
                    val sos = takAlerts.mapNotNull { a -> a.alert.lat?.let { la -> a.alert.lon?.let { lo -> Triple("⚠ " + a.alert.kind.label + ": " + a.alert.sender, la, lo) } } } +
                        takCasevacs.mapNotNull { c -> c.casevac.lat?.let { la -> c.casevac.lon?.let { lo -> Triple("✚ CASEVAC " + c.casevac.title, la, lo) } } }
                    sos.forEach { (name, la, lo) ->
                        val inside = store.covers(la, lo)
                        TextButton(enabled = inside, onClick = {
                            dest = la to lo; destName = name.drop(2); showGoTo = false
                            cx = Geo.x(lo); cy = Geo.y(la); plan()
                        }) { Text(name + (if (inside) "" else "  (off the map)")) }
                    }
                    if (units.isEmpty()) Text("No team positions known yet (they come from the TAK link on the Mesh tab).")
                    units.forEach { c: TakContact ->
                        val inside = store.covers(c.lat, c.lon)
                        TextButton(enabled = inside, onClick = {
                            dest = c.lat to c.lon; destName = c.callsign.substringBefore(" - "); showGoTo = false
                            cx = Geo.x(c.lon); cy = Geo.y(c.lat); plan()
                        }) { Text(c.callsign.substringBefore(" - ") + (if (inside) "" else "  (off the map)")) }
                    }
                }
            },
        )
    }
}

@Composable
private fun MapGpsNotice(gps: GpsReading, ask: LocationAsk) {
    GpsNotice(gps.status)
    if (gps.status == GpsReading.Status.NO_PERMISSION) {
        OutlinedButton(onClick = ask::ask) { Text(LocationPermission.action(ask.blocked)) }
        if (ask.blocked) Text(LocationPermission.BLOCKED_HELP, style = MaterialTheme.typography.bodySmall)
    }
}

@Composable
private fun DriveRouteInfo(route: RoadGraph.Route) {
    if (route.packsUsed.isNotEmpty()) {
        Text("Maps used · " + route.packsUsed.joinToString(", ") { PackLabel.of(it) }, style = MaterialTheme.typography.bodySmall)
    }
    Text(
        "Times assume speed limits and no traffic. The map does not know closures, washouts, snow, gates, road damage or private land.",
        style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant,
    )
    if (route.reducedCoverage) {
        Text(RouteSession.COVERAGE_NOTE, style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.error)
    }
}

private fun DrawScope.marker(text: TextMeasurer, x: Float, y: Float, color: Color, letter: String, density: Float) {
    drawCircle(Color.White, 11f * density, Offset(x, y))
    drawCircle(color, 9f * density, Offset(x, y))
    val m = text.measure(letter, TextStyle(color = Color.White, fontSize = 11.sp, fontWeight = FontWeight.Bold))
    drawText(m, topLeft = Offset(x - m.size.width / 2f, y - m.size.height / 2f))
}

private fun DrawScope.label(text: TextMeasurer, s: String, x: Float, y: Float) {
    val m = text.measure(s, TextStyle(color = Color.Black, fontSize = 12.sp, fontWeight = FontWeight.Bold, background = Color(0xCCFFFFFF)))
    if (x < 0 || y < 0 || x + m.size.width > size.width || y + m.size.height > size.height) return
    drawText(m, topLeft = Offset(x, y))
}
