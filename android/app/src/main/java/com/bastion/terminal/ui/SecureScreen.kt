package com.bastion.terminal.ui

import android.view.Window
import android.view.WindowManager.LayoutParams.FLAG_SECURE
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.ui.platform.LocalContext
import java.util.WeakHashMap

/** How many composed sensitive surfaces each window has (main thread only). */
private val secureUsers = WeakHashMap<Window, Int>()

/**
 * Protects the activity window while sensitive content is composed. Counted per window, so a nested sensitive
 * surface closing does not clear the flag while an outer one is still on screen.
 */
@Composable
internal fun SecureScreen(enabled: Boolean = true) {
    val window = LocalContext.current.findActivity()?.window
    DisposableEffect(window, enabled) {
        if (enabled && window != null) {
            val users = secureUsers[window] ?: 0
            if (users == 0) window.addFlags(FLAG_SECURE)
            secureUsers[window] = users + 1
        }
        onDispose {
            if (enabled && window != null) {
                val users = (secureUsers[window] ?: 1) - 1
                if (users > 0) secureUsers[window] = users
                else { secureUsers.remove(window); window.clearFlags(FLAG_SECURE) }
            }
        }
    }
}
