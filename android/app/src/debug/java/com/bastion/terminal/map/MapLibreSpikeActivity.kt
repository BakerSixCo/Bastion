package com.bastion.terminal.map

import android.app.Activity
import android.graphics.Color
import android.net.TrafficStats
import android.os.Bundle
import android.os.Process
import android.util.Log
import android.view.Gravity
import android.widget.FrameLayout
import android.widget.TextView
import org.maplibre.android.camera.CameraPosition
import org.maplibre.android.geometry.LatLng
import org.maplibre.android.maps.MapView
import org.maplibre.android.maps.Style
import java.io.File

/**
 * MapLibre renderer spike (gap plan 2; debug builds only). Draws BASTION's converted packs
 * (the .mbtiles files in `Android/media/com.bastion.terminal/maps-mbtiles/`, made by `tools/map-convert`) with the style from
 * [MapStyle], so the same scripted journey can be timed against the custom Map tab.
 *
 * Extras: `base` = topo | sat, `lat`, `lon`, `zoom`. Logs (tag MapLibreSpike) the source count, camera-idle events
 * and this app's network bytes (TrafficStats) so the run can prove zero network use. Labelled "MapLibre test" on
 * screen; no slope, sun, grid, pins or routes yet (they are part of the gate, not of this spike).
 */
class MapLibreSpikeActivity : Activity() {
    private lateinit var mapView: MapView
    private var tx0 = 0L
    private var rx0 = 0L

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        MapLibreHost.init(this)
        val uid = Process.myUid()
        tx0 = TrafficStats.getUidTxBytes(uid); rx0 = TrafficStats.getUidRxBytes(uid)

        @Suppress("DEPRECATION")
        val files = externalMediaDirs.filterNotNull().flatMap { File(it, "maps-mbtiles").listFiles()?.toList().orEmpty() }
        val base = if (intent.getStringExtra("base") == "sat") MapStyle.Kind.SAT else MapStyle.Kind.TOPO
        val sources = MapStyle.sourcesIn(files)
        val styleJson = MapStyle.build(sources, base = base)
        Log.i(TAG, "sources=${sources.size} base=${base.id} localOnly=${MapStyle.isLocalOnly(styleJson)}")

        mapView = MapView(this)
        mapView.onCreate(savedInstanceState)
        val label = TextView(this).apply {
            text = "MapLibre test (debug) · ${sources.size} local files · no network"
            setBackgroundColor(Color.argb(170, 0, 0, 0)); setTextColor(Color.WHITE); setPadding(24, 12, 24, 12)
        }
        setContentView(FrameLayout(this).apply {
            addView(mapView)
            addView(label, FrameLayout.LayoutParams(FrameLayout.LayoutParams.WRAP_CONTENT, FrameLayout.LayoutParams.WRAP_CONTENT,
                Gravity.TOP or Gravity.START))
            fitsSystemWindows = true
        })
        mapView.getMapAsync { map ->
            map.cameraPosition = CameraPosition.Builder()
                .target(LatLng(intent.getDoubleExtra("lat", 44.15), intent.getDoubleExtra("lon", -114.97)))
                .zoom(intent.getDoubleExtra("zoom", 11.0)).build()
            map.setStyle(Style.Builder().fromJson(styleJson)) { Log.i(TAG, "style loaded") }
            map.addOnCameraIdleListener {
                Log.i(TAG, "idle zoom=${"%.1f".format(map.cameraPosition.zoom)} netTx=${TrafficStats.getUidTxBytes(uid) - tx0} " +
                    "netRx=${TrafficStats.getUidRxBytes(uid) - rx0} refused=${MapLibreHost.refused}")
            }
        }
    }

    override fun onStart() { super.onStart(); mapView.onStart() }
    override fun onResume() { super.onResume(); mapView.onResume() }
    override fun onPause() { mapView.onPause(); super.onPause() }
    override fun onStop() { mapView.onStop(); super.onStop() }
    override fun onLowMemory() { super.onLowMemory(); mapView.onLowMemory() }
    override fun onSaveInstanceState(outState: Bundle) { super.onSaveInstanceState(outState); mapView.onSaveInstanceState(outState) }
    override fun onDestroy() { mapView.onDestroy(); super.onDestroy() }

    private companion object { const val TAG = "MapLibreSpike" }
}
