package com.bastion.terminal.hw

import android.app.ActivityManager
import android.content.Context
import android.os.Build
import org.json.JSONArray
import org.json.JSONObject
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

/**
 * One way BASTION's process ended, from Android's own record (gap plan 5f, 2026-12-01). Only the time and the kind
 * of exit: never the system's description text, which can carry an exception message and so user text.
 */
internal data class AppExit(val timeMillis: Long, val reason: String, val status: Int, val importance: Int) {
    fun toJson(): JSONObject = JSONObject()
        .put("time", timeMillis)
        .put("reason", reason)
        .put("status", status)
        .put("importance", importance)
}

/**
 * The last app exits (crash, ANR, low memory, native crash...) without any network: Android keeps the history
 * (`ActivityManager.getHistoricalProcessExitReasons`, Android 11+); Phone check shows it and its saved report carries
 * it, so `device-report.ps1` brings it to the PC. Standard method:
 * https://developer.android.com/reference/android/app/ApplicationExitInfo
 */
internal object ExitHistory {
    const val MAX = 10

    /** `ApplicationExitInfo.REASON_*` in plain words (numbers, so no API-level constant is inlined; ExitHistoryTest). */
    fun reasonText(code: Int): String = when (code) {
        1 -> "closed itself"                 // REASON_EXIT_SELF
        2 -> "stopped by a signal"           // REASON_SIGNALED
        3 -> "low memory"                    // REASON_LOW_MEMORY
        4 -> "crash"                         // REASON_CRASH
        5 -> "native crash"                  // REASON_CRASH_NATIVE
        6 -> "not responding (ANR)"          // REASON_ANR
        7 -> "failed to start"               // REASON_INITIALIZATION_FAILURE
        8 -> "a permission changed"          // REASON_PERMISSION_CHANGE
        9 -> "used too many resources"       // REASON_EXCESSIVE_RESOURCE_USAGE
        10 -> "force-stopped or closed from Recents" // REASON_USER_REQUESTED
        11 -> "stopped by the user"          // REASON_USER_STOPPED
        12 -> "something it needs stopped"   // REASON_DEPENDENCY_DIED
        13 -> "other"                        // REASON_OTHER
        14 -> "frozen by Android"            // REASON_FREEZER (Android 13)
        15 -> "app turned off or on"         // REASON_PACKAGE_STATE_CHANGE (Android 14)
        16 -> "updated"                      // REASON_PACKAGE_UPDATED (Android 14)
        else -> "unknown"
    }

    /** Newest first; empty before Android 11 or if Android refuses. */
    fun read(context: Context): List<AppExit> {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.R) return emptyList()
        val am = context.getSystemService(ActivityManager::class.java) ?: return emptyList()
        return runCatching { am.getHistoricalProcessExitReasons(context.packageName, 0, MAX) }.getOrDefault(emptyList())
            .map { AppExit(it.timestamp, reasonText(it.reason), it.status, it.importance) }
    }

    fun describeLines(exits: List<AppExit>?, sdk: Int = Build.VERSION.SDK_INT): List<String> = when {
        sdk < Build.VERSION_CODES.R -> listOf("App exits · Android 11 or newer keeps this record.")
        exits == null -> listOf("App exits · not read.")
        exits.isEmpty() -> listOf("App exits · none recorded by Android.")
        else -> {
            val f = SimpleDateFormat("yyyy-MM-dd HH:mm", Locale.US)
            listOf("Last app exits (Android's record, newest first; no message text):") +
                exits.map { "  ${f.format(Date(it.timeMillis))} · ${it.reason}" }
        }
    }

    fun toJson(exits: List<AppExit>?): Any = exits?.let { list -> JSONArray().apply { list.forEach { put(it.toJson()) } } } ?: JSONObject.NULL
}
