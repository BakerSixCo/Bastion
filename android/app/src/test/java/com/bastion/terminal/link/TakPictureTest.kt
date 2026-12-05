package com.bastion.terminal.link

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class TakPictureTest {
    private fun unit(uid: String, seen: Long, stale: Long? = null) =
        TakContact(uid, uid, "a-f-G-U-C", 40.0, -105.0, null, null, null, seen, stale)
    private fun alert(uid: String = "A-9-1-1", kind: AlertKind = AlertKind.EMERGENCY_911, sender: String = "A", senderUid: String? = "A") =
        Cot.Event.Alert(TakAlert(uid, kind, sender, senderUid, 40.0, -105.0, 0L, null))

    @Test
    fun alert_repeatsDoNotReRaiseOrUndoADismissal() {
        val p = TakPicture()
        assertTrue(p.apply(alert(), 1_000) is TakPicture.News.AlertRaised)
        p.dismissAlert("A-9-1-1")
        // ATAK repeats an active alert every few seconds: no new notice, still dismissed, last-heard time moves.
        assertNull(p.apply(alert(), 11_000))
        assertTrue(p.alerts.single().dismissed)
        assertEquals(1_000L, p.alerts.single().firstAt)
        assertEquals(11_000L, p.alerts.single().lastAt)
        // A different kind from the same sender is new.
        assertTrue(p.apply(alert(kind = AlertKind.IN_CONTACT), 12_000) is TakPicture.News.AlertRaised)
        assertFalse(p.alerts.single().dismissed)
        // Heard again after a long silence: raised again.
        p.dismissAlert("A-9-1-1")
        assertTrue(p.apply(alert(kind = AlertKind.IN_CONTACT), 12_000 + TakPicture.ALERT_QUIET_MS + 1) is TakPicture.News.AlertRaised)
    }

    @Test
    fun alert_staysPastItsTenSecondStaleUntilCancelled() {
        val p = TakPicture()
        p.apply(alert(), 0)
        // A mesh drops repeats: the alert is not hidden when its 10-second stale passes.
        assertFalse(p.prune(10 * 60_000))
        assertEquals(1, p.alerts.size)
        val news = p.apply(Cot.Event.AlertCancel("A-9-1-1", null), 11 * 60_000)
        assertTrue(news is TakPicture.News.AlertCancelled)
        assertTrue(p.alerts.isEmpty())
        // A cancel for something unknown changes nothing.
        assertNull(p.apply(Cot.Event.AlertCancel("nope", null), 0))
        // It does expire after a day without a word.
        p.apply(alert(), 0)
        assertTrue(p.prune(TakPicture.ALERT_KEEP_MS + 1))
        assertTrue(p.alerts.isEmpty())
    }

    @Test
    fun delete_removesMarkerShapeAndCasevac() {
        val p = TakPicture()
        p.apply(Cot.Event.Contact(unit("m-1", 0)), 0)
        p.apply(Cot.Event.Drawing(TakDrawing("d-1", "Line", DrawingKind.LINE, listOf(40.0 to -105.0, 40.1 to -105.0), seenAt = 0)), 0)
        p.apply(Cot.Event.Casevac(TakCasevac("c-1", "CASEVAC.1", 40.0, -105.0, emptyList(), 0, null)), 0)
        for (uid in listOf("m-1", "d-1", "c-1")) p.apply(Cot.Event.Delete(uid), 1)
        assertTrue(p.contacts.isEmpty() && p.drawings.isEmpty() && p.casevacs.isEmpty())
    }

    @Test
    fun units_areKeptAsLastKnownPositionsThenDropped() {
        val p = TakPicture()
        p.apply(Cot.Event.Contact(unit("u-1", seen = 0, stale = 15 * 60_000)), 0)
        p.apply(Cot.Event.Contact(unit("u-2", seen = 0)), 0)
        // Stale but kept (the screen marks it stale and shows its age).
        assertFalse(p.prune(60 * 60_000))
        assertTrue(p.contacts.single { it.uid == "u-1" }.isStale(60 * 60_000))
        assertTrue(p.prune(15 * 60_000 + TakPicture.STALE_GRACE_MS + 1))
        assertTrue(p.contacts.isEmpty())
        // A newer report replaces the old one, it is not added twice.
        p.apply(Cot.Event.Contact(unit("u-3", 0)), 0)
        p.apply(Cot.Event.Contact(unit("u-3", 5)), 5)
        assertEquals(1, p.contacts.size)
        assertEquals(5L, p.contacts.single().seenAt)
    }

    @Test
    fun casevac_raisedOnceThenUpdated() {
        val p = TakPicture()
        val c = TakCasevac("c-1", "CASEVAC.1", 40.0, -105.0, listOf("Line 3 urgent patients" to "1"), 0, null)
        assertTrue(p.apply(Cot.Event.Casevac(c), 0) is TakPicture.News.CasevacRaised)
        assertNull(p.apply(Cot.Event.Casevac(c.copy(fields = listOf("Line 3 urgent patients" to "2"))), 5))
        assertEquals("2", p.casevacs.single().casevac.fields.single().second)
        p.dismissCasevac("c-1")
        assertTrue(p.casevacs.single().dismissed)
    }
}
