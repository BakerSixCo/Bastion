package com.bastion.terminal.device

import android.os.UserManager
import android.provider.Settings

internal object KioskPolicy {
    const val SETTINGS_PACKAGE = "com.android.settings"
    // The Settings pairing activity has its own action on AOSP. Keep it in BASTION's task.
    const val PAIR_RADIO = "android.settings.BLUETOOTH_PAIRING_SETTINGS"

    fun phoneSettingsAction(kiosk: Boolean): String = if (kiosk) PAIR_RADIO else Settings.ACTION_SETTINGS

    fun restrictions(enabled: Boolean, debug: Boolean): Set<String> {
        if (!enabled) return emptySet()
        val base = setOf(
            UserManager.DISALLOW_FACTORY_RESET,
            UserManager.DISALLOW_SAFE_BOOT,
            UserManager.DISALLOW_ADD_USER,
            UserManager.DISALLOW_USB_FILE_TRANSFER,
        )
        return if (debug) base else base + UserManager.DISALLOW_DEBUGGING_FEATURES
    }
}
