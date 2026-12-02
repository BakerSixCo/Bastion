package com.bastion.terminal.link

/** An alert as BASTION shows it: when it was first and last heard, and whether this phone's user dismissed it. */
data class AlertState(val alert: TakAlert, val firstAt: Long, val lastAt: Long, val dismissed: Boolean = false)

data class CasevacState(val casevac: TakCasevac, val firstAt: Long, val dismissed: Boolean = false)

/**
 * What the TAK network currently says, kept honest (owner 12-01: bring in everything ATAK shows, act on it in ATAK):
 * reports expire when their sender said they would, deletions are applied, and an emergency alert is never hidden
 * silently. Pure and JVM-tested ([TakPictureTest]); held in memory only, like the GPS fix.
 *
 * - Units and markers: marked stale from their CoT stale time, but kept as a last known position (with its age) until
 *   [STALE_GRACE_MS] after it, or [NO_STALE_KEEP_MS] after last heard when the sender gave no stale time.
 * - Alerts: ATAK re-sends an active alert every few seconds with a 10-second stale time
 *   (ATAK-CIV `EmergencyManager`), and a mesh drops some of those. So an alert stays until its sender cancels it, the
 *   user dismisses it, or [ALERT_KEEP_MS] pass; the screen shows when it was last heard. A dismissed alert that keeps
 *   repeating stays dismissed; one heard again after [ALERT_QUIET_MS] of silence, or with a different kind, shows again.
 * - Routes and shapes: kept until deleted or [DRAWING_KEEP_MS] after last heard, marked old after their stale time.
 * - CASEVAC requests: kept until deleted or [CASEVAC_KEEP_MS].
 */
class TakPicture {
    var contacts: List<TakContact> = emptyList(); private set
    var alerts: List<AlertState> = emptyList(); private set
    var drawings: List<TakDrawing> = emptyList(); private set
    var casevacs: List<CasevacState> = emptyList(); private set

    /** What changed that the user must hear about now (new or re-raised alerts and new CASEVAC requests). */
    sealed class News {
        data class AlertRaised(val alert: AlertState) : News()
        data class AlertCancelled(val alert: AlertState) : News()
        data class CasevacRaised(val casevac: CasevacState) : News()
    }

    /** Applies one parsed event received at [now]; returns news for the notifier, if any. */
    fun apply(e: Cot.Event, now: Long): News? {
        when (e) {
            is Cot.Event.Contact -> contacts = (listOf(e.contact) + contacts.filterNot { it.uid == e.contact.uid }).take(MAX_CONTACTS)
            is Cot.Event.Drawing -> drawings = (listOf(e.drawing) + drawings.filterNot { it.uid == e.drawing.uid }).take(MAX_DRAWINGS)
            is Cot.Event.Delete -> {
                contacts = contacts.filterNot { it.uid == e.uid }
                drawings = drawings.filterNot { it.uid == e.uid }
                casevacs = casevacs.filterNot { it.casevac.uid == e.uid }
            }
            is Cot.Event.Alert -> {
                val a = e.alert
                val old = alerts.firstOrNull { it.alert.uid == a.uid }
                val same = old != null && old.alert.kind == a.kind && now - old.lastAt <= ALERT_QUIET_MS
                val state = if (same) old!!.copy(alert = a, lastAt = now) else AlertState(a, now, now)
                alerts = (listOf(state) + alerts.filterNot { it.alert.uid == a.uid }).take(MAX_ALERTS)
                return if (same) null else News.AlertRaised(state)
            }
            is Cot.Event.AlertCancel -> {
                // ATAK cancels with the alert's own uid; a cancel naming the sender clears that sender's alerts too.
                val gone = alerts.filter { it.alert.uid == e.uid || (e.senderUid != null && it.alert.senderUid == e.senderUid) }
                alerts = alerts - gone.toSet()
                return gone.firstOrNull()?.let { News.AlertCancelled(it) }
            }
            is Cot.Event.Casevac -> {
                val old = casevacs.firstOrNull { it.casevac.uid == e.casevac.uid }
                val state = old?.copy(casevac = e.casevac) ?: CasevacState(e.casevac, now)
                casevacs = (listOf(state) + casevacs.filterNot { it.casevac.uid == e.casevac.uid }).take(MAX_CASEVACS)
                return if (old == null) News.CasevacRaised(state) else null
            }
            is Cot.Event.Chat, Cot.Event.Other -> Unit
        }
        return null
    }

    /** Drops what has expired; true if anything changed. */
    fun prune(now: Long): Boolean {
        val c = contacts.filter { keepContact(it, now) }
        val a = alerts.filter { now - it.lastAt <= ALERT_KEEP_MS }
        val d = drawings.filter { now - it.seenAt <= DRAWING_KEEP_MS }
        val m = casevacs.filter { now - it.firstAt <= CASEVAC_KEEP_MS }
        val changed = c.size != contacts.size || a.size != alerts.size || d.size != drawings.size || m.size != casevacs.size
        contacts = c; alerts = a; drawings = d; casevacs = m
        return changed
    }

    fun dismissAlert(uid: String) { alerts = alerts.map { if (it.alert.uid == uid) it.copy(dismissed = true) else it } }
    fun dismissCasevac(uid: String) { casevacs = casevacs.map { if (it.casevac.uid == uid) it.copy(dismissed = true) else it } }

    fun clear() { contacts = emptyList(); alerts = emptyList(); drawings = emptyList(); casevacs = emptyList() }

    companion object {
        const val MAX_CONTACTS = 200
        const val MAX_DRAWINGS = 200
        const val MAX_ALERTS = 20
        const val MAX_CASEVACS = 20
        const val STALE_GRACE_MS = 12 * 3_600_000L
        const val NO_STALE_KEEP_MS = 12 * 3_600_000L
        const val ALERT_QUIET_MS = 10 * 60_000L
        const val ALERT_KEEP_MS = 24 * 3_600_000L
        const val DRAWING_KEEP_MS = 7 * 24 * 3_600_000L
        const val CASEVAC_KEEP_MS = 24 * 3_600_000L

        fun keepContact(c: TakContact, now: Long): Boolean =
            if (c.staleAt != null) now <= c.staleAt + STALE_GRACE_MS else now - c.seenAt <= NO_STALE_KEEP_MS
    }
}
