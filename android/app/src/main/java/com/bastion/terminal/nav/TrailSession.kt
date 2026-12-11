package com.bastion.terminal.nav

import android.content.Context
import android.os.SystemClock
import com.bastion.terminal.BastionService
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch

/**
 * The one retrace trail ([Trail], [Retrace]), held in memory while BASTION runs. Nothing here is written to storage
 * (`TrailTest` checks the source): closing BASTION, a phone restart or the wipe PIN's restart loses it.
 *
 * While a trail records or guides, [BastionService] runs as a location foreground service, so GPS keeps coming with
 * the screen off (Android's supported way; the service is started from the screen, as Android 14+ requires).
 */
internal class TrailSession private constructor(private val app: Context) {
    enum class Mode { OFF, RECORDING, RETRACING }

    data class State(
        val mode: Mode = Mode.OFF,
        val points: List<Trail.Point> = emptyList(),
        val lengthM: Double = 0.0,
        val full: Boolean = false,
        val step: Retrace.Step? = null,
    )

    private var trail = Trail()
    private var retrace: Retrace? = null
    private val _state = MutableStateFlow(State())
    val state: StateFlow<State> = _state
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.Main.immediate)
    private var job: Job? = null
    private val loc = LocationSource.get(app)

    val active: Boolean get() = _state.value.mode != Mode.OFF

    /** Starts recording, or carries on with the trail there is. */
    fun record() {
        if (_state.value.mode == Mode.RECORDING) return
        retrace = null
        publish(Mode.RECORDING)
        follow()
    }

    /** Stops recording and guides back along the trail, newest point first. */
    fun walkBack() {
        if (trail.points.isEmpty()) return
        retrace = Retrace(trail.points)
        publish(Mode.RETRACING)
        follow()
        loc.readingNow().fix?.let(::onFix)
    }

    /** Stops recording or guiding; the trail stays in memory. */
    fun stop() {
        job?.cancel()
        job = null
        retrace = null
        publish(Mode.OFF)
        BastionService.sync(app)
    }

    fun forget() {
        trail = Trail()
        stop()
    }

    private fun follow() {
        loc.start()
        loc.freshFix()
        BastionService.sync(app)
        if (job == null) job = scope.launch {
            loc.reading.collect { reading ->
                val f = reading.fix
                if (f != null) onFix(f)
                else if (_state.value.mode == Mode.RETRACING) _state.value = _state.value.copy(step = null)
            }
        }
    }

    private fun onFix(f: Nav.Fix) {
        val now = SystemClock.elapsedRealtime()
        when (_state.value.mode) {
            Mode.RECORDING -> if (trail.add(f, now)) publish(Mode.RECORDING)
            Mode.RETRACING -> {
                val fresh = f.elapsedMs != null && now - f.elapsedMs <= Trail.STALE_MS
                val step = if (fresh) retrace?.update(f) else null
                _state.value = _state.value.copy(step = step)
            }
            Mode.OFF -> Unit
        }
    }

    private fun publish(mode: Mode) {
        _state.value = State(mode, trail.points.toList(), trail.lengthM, trail.full, if (mode == Mode.RETRACING) _state.value.step else null)
    }

    companion object {
        // Holds the application context only (get() passes applicationContext), which lives as long as the process.
        @android.annotation.SuppressLint("StaticFieldLeak")
        @Volatile private var inst: TrailSession? = null
        fun get(context: Context): TrailSession =
            inst ?: synchronized(this) { inst ?: TrailSession(context.applicationContext).also { inst = it } }

        /** Without creating the session: is a trail recording or guiding? */
        fun mode(): Mode = inst?.state?.value?.mode ?: Mode.OFF
    }
}
