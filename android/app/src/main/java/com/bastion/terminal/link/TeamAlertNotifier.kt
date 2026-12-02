package com.bastion.terminal.link

import android.Manifest
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import androidx.core.app.NotificationCompat
import androidx.core.app.NotificationManagerCompat
import androidx.core.content.ContextCompat
import com.bastion.terminal.MainActivity

/**
 * A loud notification for a TAK team alert or CASEVAC request (owner 12-01). The text names who sent what, nothing
 * more: the network's words are shown as data, never acted on. Tapping opens BASTION's Home, where the banner gives
 * distance and bearing and an "Open ATAK" button; acting on the alert (answering, cancelling) happens in ATAK.
 */
object TeamAlertNotifier {
    const val CHANNEL = "team_alerts"

    fun ensureChannel(ctx: Context) {
        val nm = ctx.getSystemService(NotificationManager::class.java)
        if (nm.getNotificationChannel(CHANNEL) != null) return
        nm.createNotificationChannel(NotificationChannel(CHANNEL, "Team alerts (TAK)", NotificationManager.IMPORTANCE_HIGH).apply {
            description = "911, in-contact and other TAK alerts and CASEVAC requests from your team"
            enableVibration(true)
        })
    }

    fun post(ctx: Context, news: TakPicture.News) {
        if (Build.VERSION.SDK_INT >= 33 &&
            ContextCompat.checkSelfPermission(ctx, Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED) return
        ensureChannel(ctx)
        val (id, title, text) = when (news) {
            is TakPicture.News.AlertRaised -> Triple(news.alert.alert.uid, "${news.alert.alert.kind.label}: ${news.alert.alert.sender}",
                "Open BASTION for distance and direction; answer it in ATAK.")
            is TakPicture.News.AlertCancelled -> Triple(news.alert.alert.uid, "Cancelled: ${news.alert.alert.kind.label} from ${news.alert.alert.sender}",
                "The sender cancelled this alert.")
            is TakPicture.News.CasevacRaised -> Triple(news.casevac.casevac.uid, "CASEVAC request: ${news.casevac.casevac.title}",
                "Open BASTION to read the 9-line; answer it in ATAK.")
        }
        val open = PendingIntent.getActivity(ctx, 0, Intent(ctx, MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP),
            PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT)
        val n = NotificationCompat.Builder(ctx, CHANNEL)
            .setSmallIcon(android.R.drawable.stat_sys_warning)
            .setContentTitle(title.take(120))
            .setContentText(text)
            .setCategory(NotificationCompat.CATEGORY_ALARM)
            .setPriority(if (news is TakPicture.News.AlertCancelled) NotificationCompat.PRIORITY_DEFAULT else NotificationCompat.PRIORITY_MAX)
            .setOnlyAlertOnce(news is TakPicture.News.AlertCancelled)
            .setAutoCancel(true)
            .setContentIntent(open)
            .build()
        runCatching { NotificationManagerCompat.from(ctx).notify(TAG, id.hashCode(), n) }
    }

    private const val TAG = "team_alert"
}
