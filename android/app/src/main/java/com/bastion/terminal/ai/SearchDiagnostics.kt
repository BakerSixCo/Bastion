package com.bastion.terminal.ai

import android.util.Log
import com.bastion.terminal.BuildConfig

internal enum class SearchEvent(val tag: String, val label: String) {
    ASK("BastionAI", "search"),
    ZIM_SEARCH("BastionZim", "full-text search"),
    ZIM_TITLE("BastionZim", "title search"),
}

internal object SearchDiagnostics {
    fun counts(event: SearchEvent, results: Int, elapsedMs: Long) {
        Log.i(event.tag, "${event.label} results=$results elapsedMs=$elapsedMs")
    }

    inline fun detail(event: SearchEvent, message: () -> String) {
        if (BuildConfig.DEBUG) Log.i(event.tag, message())
    }
}
