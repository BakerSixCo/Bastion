package com.bastion.terminal.link

import android.Manifest
import android.app.NotificationManager
import android.content.pm.PackageManager
import android.os.Build
import androidx.core.content.ContextCompat
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Assume.assumeTrue
import org.junit.Test
import org.junit.runner.RunWith

/**
 * The team alert channels on a real Android build: no sound and no vibration of their own (BASTION plays the slow low
 * waveform itself, since One UI overrides channel patterns), and the earlier channels gone. Posts the labelled sample
 * once, so a person holding the phone feels it; `dumpsys vibrator_manager` then shows what played.
 */
@RunWith(AndroidJUnit4::class)
class TeamAlertBuzzDeviceTest {
    private val ctx = InstrumentationRegistry.getInstrumentation().targetContext

    @Test
    fun channelsAreSilentAndTheSamplePlays() {
        TeamAlertNotifier.ensureChannel(ctx)
        val nm = ctx.getSystemService(NotificationManager::class.java)
        for (id in listOf(TeamAlertNotifier.CHANNEL, TeamAlertNotifier.QUIET_CHANNEL)) {
            val ch = nm.getNotificationChannel(id)!!
            assertNull("$id: no sound", ch.sound)
            assertFalse("$id: no channel vibration", ch.shouldVibrate())
        }
        for (old in listOf("team_alerts", "team_alerts_felt")) assertNull("earlier channel $old is gone", nm.getNotificationChannel(old))

        assumeTrue("notifications allowed", Build.VERSION.SDK_INT < 33 ||
            ContextCompat.checkSelfPermission(ctx, Manifest.permission.POST_NOTIFICATIONS) == PackageManager.PERMISSION_GRANTED)
        assertTrue(TeamAlertNotifier.sample(ctx))
        // Let it play out (the test process ending would cut it), then read what the motor played.
        Thread.sleep(TeamAlertBuzz.TIMINGS.sum() + 1_500)
        val log = InstrumentationRegistry.getInstrumentation().uiAutomation.executeShellCommand("dumpsys vibrator_manager")
            .let { pfd -> android.os.ParcelFileDescriptor.AutoCloseInputStream(pfd).bufferedReader().use { it.readText() } }
        val ours = log.lines().filter { "usage: ALARM" in it && ctx.packageName in it }
        // Emulators may keep no vibration history; a phone with a motor must show the whole pattern, finished.
        if (ours.isNotEmpty()) {
            val last = ours.maxBy { it.trim().take(18) }
            assertTrue(last, "finished" in last && "amplitude=0.39" in last || "finished" in last && "duration: 10" in last)
        }
    }
}
