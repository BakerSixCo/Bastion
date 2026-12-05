package com.bastion.terminal.link

import android.Manifest
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.media.AudioAttributes
import android.os.Build
import android.os.VibrationAttributes
import android.os.VibrationEffect
import android.os.Vibrator
import android.os.VibratorManager
import androidx.core.app.NotificationCompat
import androidx.core.app.NotificationManagerCompat
import androidx.core.content.ContextCompat
import com.bastion.terminal.MainActivity

/**
 * The slow, low vibration of a team alert (owner 12-01: "a slow low vibration that can be felt but not heard"). No
 * sound: noise discipline. Soft ramps and a low strength keep the motor from buzzing audibly; long, slow pulses are what
 * a body notices through clothing. About ten seconds in all, like the attention signal of Wireless Emergency Alerts,
 * then it stops (it does not repeat until answered, which drains a battery in a pack). Pattern pure and JVM-tested.
 */
object TeamAlertBuzz {
    /** One pulse: rise, hold, fall, rest (ms) at these strengths (0..255). */
    private val PULSE_MS = longArrayOf(150, 500, 150, 700)
    private val PULSE_AMP = intArrayOf(45, 100, 45, 0)
    const val PULSES = 7

    /** Timings for [VibrationEffect.createWaveform]: a leading 0 ms rest, then the pulses. */
    val TIMINGS: LongArray = longArrayOf(0) + (1..PULSES).flatMap { PULSE_MS.toList() }.toLongArray()
    val AMPLITUDES: IntArray = intArrayOf(0) + (1..PULSES).flatMap { PULSE_AMP.toList() }.toIntArray()

    /** On/off only, for phones that cannot set the strength: the same rhythm, each pulse a single 800 ms "on". */
    val ON_OFF: LongArray = longArrayOf(0) + (1..PULSES).flatMap { listOf(800L, 700L) }.toLongArray()

    private fun vibrator(ctx: Context): Vibrator? =
        if (Build.VERSION.SDK_INT >= 31) ctx.getSystemService(VibratorManager::class.java)?.defaultVibrator
        else @Suppress("DEPRECATION") ctx.getSystemService(Vibrator::class.java)

    /**
     * Plays the pattern with alarm priority: Android lets an alarm vibrate from the background, on Mute and through Do
     * Not Disturb's default (alarms allowed), as an emergency should. Called only after the alert's notification was
     * shown, so turning team alerts off in the phone's settings also stops the vibration.
     */
    fun play(ctx: Context) {
        val v = vibrator(ctx) ?: return
        if (!v.hasVibrator()) return
        val effect = if (v.hasAmplitudeControl()) VibrationEffect.createWaveform(TIMINGS, AMPLITUDES, -1)
        else VibrationEffect.createWaveform(ON_OFF, -1)
        runCatching {
            if (Build.VERSION.SDK_INT >= 33) v.vibrate(effect, VibrationAttributes.createForUsage(VibrationAttributes.USAGE_ALARM))
            else @Suppress("DEPRECATION") v.vibrate(effect, AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_ALARM).build())
        }
    }

    /** Stops it early: the sender cancelled the alert. */
    fun stop(ctx: Context) { runCatching { vibrator(ctx)?.cancel() } }
}

/**
 * A notification for a TAK team alert or CASEVAC request (owner 12-01), felt not heard ([TeamAlertBuzz]). The text
 * names who sent what, nothing more: the network's words are shown as data, never acted on. Tapping opens BASTION's
 * Home, where the banner gives distance and bearing and an "Open ATAK" button; acting on the alert happens in ATAK.
 * A cancellation goes to a second, silent channel and stops the vibration.
 */
object TeamAlertNotifier {
    /**
     * The alert channel makes no sound and no vibration of its own: BASTION plays [TeamAlertBuzz] itself, because
     * Samsung's One UI swaps a channel's vibration for its own short buzz (seen on the S24+ 12-01: our 10.5 s waveform
     * was set on the channel and a 1.1 s Samsung pattern played). Android fixes a channel's sound and vibration once it
     * is created, so the earlier versions are deleted rather than changed.
     */
    const val CHANNEL = "team_alerts_silent"
    const val QUIET_CHANNEL = "team_alert_updates"
    private val OLD_CHANNELS = listOf("team_alerts", "team_alerts_felt")

    fun ensureChannel(ctx: Context) {
        val nm = ctx.getSystemService(NotificationManager::class.java)
        OLD_CHANNELS.forEach { if (nm.getNotificationChannel(it) != null) nm.deleteNotificationChannel(it) }
        if (nm.getNotificationChannel(CHANNEL) == null) {
            nm.createNotificationChannel(NotificationChannel(CHANNEL, "Team alerts (TAK)", NotificationManager.IMPORTANCE_HIGH).apply {
                description = "911, in-contact and other TAK alerts and CASEVAC requests from your team. BASTION vibrates the " +
                    "phone slowly for about ten seconds, no sound. Turning this off also stops the vibration."
                setSound(null, null)
                enableVibration(false)
            })
        }
        if (nm.getNotificationChannel(QUIET_CHANNEL) == null) {
            nm.createNotificationChannel(NotificationChannel(QUIET_CHANNEL, "Team alert updates (TAK)", NotificationManager.IMPORTANCE_DEFAULT).apply {
                description = "An alert was cancelled by its sender. Silent."
                setSound(null, null)
                enableVibration(false)
            })
        }
    }

    fun post(ctx: Context, news: TakPicture.News) {
        val (id, title, text) = when (news) {
            is TakPicture.News.AlertRaised -> Triple(news.alert.alert.uid, "${news.alert.alert.kind.label}: ${news.alert.alert.sender}",
                "Open BASTION for distance and direction; answer it in ATAK.")
            is TakPicture.News.AlertCancelled -> Triple(news.alert.alert.uid, "Cancelled: ${news.alert.alert.kind.label} from ${news.alert.alert.sender}",
                "The sender cancelled this alert.")
            is TakPicture.News.CasevacRaised -> Triple(news.casevac.casevac.uid, "CASEVAC request: ${news.casevac.casevac.title}",
                "Open BASTION to read the 9-line; answer it in ATAK.")
        }
        val quiet = news is TakPicture.News.AlertCancelled
        if (quiet) TeamAlertBuzz.stop(ctx)
        if (show(ctx, id, title, text, quiet) && !quiet) TeamAlertBuzz.play(ctx)
    }

    /** A sample so the person can feel the vibration; says plainly that it is not an alert. */
    fun sample(ctx: Context): Boolean = show(ctx, "BASTION-sample", "Sample: this is how a team alert feels",
        "Not a real alert. Turn team alerts off in the phone's notification settings for BASTION.", quiet = false)
        .also { if (it) TeamAlertBuzz.play(ctx) }

    /** Shows the notification; false (and so no vibration) when the person has turned it off. */
    private fun show(ctx: Context, id: String, title: String, text: String, quiet: Boolean): Boolean {
        if (Build.VERSION.SDK_INT >= 33 &&
            ContextCompat.checkSelfPermission(ctx, Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED) return false
        ensureChannel(ctx)
        val nm = ctx.getSystemService(NotificationManager::class.java)
        val channel = if (quiet) QUIET_CHANNEL else CHANNEL
        if (!nm.areNotificationsEnabled() || nm.getNotificationChannel(channel)?.importance == NotificationManager.IMPORTANCE_NONE) return false
        val open = PendingIntent.getActivity(ctx, 0, Intent(ctx, MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP),
            PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT)
        val n = NotificationCompat.Builder(ctx, channel)
            .setSmallIcon(android.R.drawable.stat_sys_warning)
            .setContentTitle(title.take(120))
            .setContentText(text)
            .setCategory(if (quiet) NotificationCompat.CATEGORY_STATUS else NotificationCompat.CATEGORY_ALARM)
            .setPriority(if (quiet) NotificationCompat.PRIORITY_DEFAULT else NotificationCompat.PRIORITY_MAX)
            .setAutoCancel(true)
            .setContentIntent(open)
            .build()
        return runCatching { NotificationManagerCompat.from(ctx).notify(TAG, id.hashCode(), n) }.isSuccess
    }

    private const val TAG = "team_alert"
}
