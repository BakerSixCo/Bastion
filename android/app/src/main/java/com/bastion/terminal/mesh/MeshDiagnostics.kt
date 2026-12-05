package com.bastion.terminal.mesh

import android.util.Log
import com.bastion.terminal.BuildConfig

internal enum class MeshEvent(val label: String) {
    PIN("pin-saved"),
    POSITION("nav-answered"),
    ROUTE("nav-route"),
    NEAREST("nav-nearest"),
    CARD("auto-answered"),
    FAILURE("auto-answer-failed"),
}

internal object MeshDiagnostics {
    private const val TAG = "BastionMesh"

    fun record(event: MeshEvent, count: Int = 1, bytes: Int = 0) {
        Log.i(TAG, "${event.label} count=$count bytes=$bytes")
    }

    inline fun detail(event: MeshEvent, message: () -> String) {
        if (BuildConfig.DEBUG) Log.i(TAG, "${event.label} ${message()}")
    }
}
