package com.bastion.terminal

import android.content.Intent
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import com.bastion.terminal.security.AppLock
import com.bastion.terminal.ui.BastionApp
import com.bastion.terminal.ui.BastionTheme

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        com.bastion.terminal.ui.ScreenTurn.apply(this)
        com.bastion.terminal.ui.ThemeChoice.load(this)
        setContent {
            BastionTheme {
                BastionApp()
            }
        }
    }

    /** BASTION is the home screen and the Home button was pressed: show Home (singleTask, like a launcher). */
    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        if (intent.hasCategory(Intent.CATEGORY_HOME)) com.bastion.terminal.ui.HomePress.count.value++
    }

    override fun onResume() {
        super.onResume()
        AppLock.checkSession()
        // Kiosk mode, when BASTION is the device manager and the owner switched it on.
        com.bastion.terminal.ui.Kiosk.sync(this)
    }

    override fun onStop() {
        AppLock.lockSession()
        super.onStop()
    }

    override fun onUserInteraction() {
        super.onUserInteraction()
        AppLock.recordInteraction()
    }
}
