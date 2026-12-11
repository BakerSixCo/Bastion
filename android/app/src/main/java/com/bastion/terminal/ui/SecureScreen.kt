package com.bastion.terminal.ui

import android.view.WindowManager.LayoutParams.FLAG_SECURE
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.ui.platform.LocalContext

/** Protects the activity window while sensitive content is composed. */
@Composable
internal fun SecureScreen(enabled: Boolean = true) {
    val window = LocalContext.current.findActivity()?.window
    DisposableEffect(window, enabled) {
        if (enabled) window?.addFlags(FLAG_SECURE)
        onDispose { if (enabled) window?.clearFlags(FLAG_SECURE) }
    }
}
