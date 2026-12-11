package com.bastion.terminal.mesh

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class MeshBridgeTest {

    @Test
    fun fit_shortTextIsCleanedButNotShortened() {
        val (t, cut) = MeshBridge.fit("Rally at the north water tower [1].\n\n  Bring water [2, 3].")
        assertEquals("Rally at the north water tower.\nBring water.", t)
        assertFalse(cut)
    }

    @Test
    fun fit_leavesOverLimitTextForManualEditing() {
        val long = (1..80).joinToString(" ") { "word$it" }
        val (t, cut) = MeshBridge.fit(long)
        assertEquals(long, t)
        assertFalse(cut)
        assertTrue(MeshBridge.byteLength(t) > MeshBridge.MAX_BYTES)
    }

    @Test
    fun fit_preservesOverLimitMultibyteText() {
        val emoji = "🚑".repeat(100) // 4 bytes each
        val (t, cut) = MeshBridge.fit(emoji)
        assertEquals(emoji, t)
        assertEquals(400, MeshBridge.byteLength(t))
        assertFalse(cut)
    }

    @Test
    fun navigation_sendsWholeSummaryAndLegsInOrder() {
        val message = MeshBridge.navigationRoute("Mock route.", listOf("1. Mock leg A.", "2. Mock leg B."))
        assertEquals("NAV: Mock route. 1. Mock leg A. 2. Mock leg B.", message)
    }

    @Test
    fun navigation_accountsForPrefixAtExactByteLimit() {
        val summary = "é".repeat(95) + "."
        val message = MeshBridge.navigationRoute(summary, listOf("Leg"))
        assertEquals("NAV: $summary Leg", message)
        assertEquals(MeshBridge.MAX_BYTES, MeshBridge.byteLength(message))
    }

    @Test
    fun navigation_keepsWholeLeadingLegsAndTheOmissionNoticeInOneMessage() {
        val legs = (1..4).map { "$it. " + "é".repeat(39) + "." }
        val message = MeshBridge.navigationRoute("Mock route.", legs)
        assertEquals(
            "NAV: Mock route. ${legs[0]} +3 more legs, too long for radio.",
            message,
        )
        assertTrue(MeshBridge.byteLength(message) <= MeshBridge.MAX_BYTES)
    }

    @Test
    fun navigation_omitsAnOversizedLegAndAllFollowingLegs() {
        val longLeg = "1. Mock leg A. " + "é".repeat(100)
        val message = MeshBridge.navigationRoute("Mock route.", listOf(longLeg, "2. Mock leg B."))
        assertEquals("NAV: Mock route. +2 more legs, too long for radio.", message)
    }

    @Test
    fun navigation_usesABoundedNoticeForAnOversizedSummary() {
        val longSummary = "Mock route. " + "é".repeat(100)
        assertEquals("NAV: Route summary too long for radio.", MeshBridge.navigationRoute(longSummary, emptyList()))
    }

    @Test
    fun navigation_usesABoundedNoticeWhenTheSummaryAndOmissionNoticeCannotFitTogether() {
        val summary = "é".repeat(97) + "."
        val message = MeshBridge.navigationRoute(summary, listOf("1. Mock leg A."))
        assertEquals("NAV: Route summary too long for radio. +1 more legs, too long for radio.", message)
        assertTrue(MeshBridge.byteLength(message) <= MeshBridge.MAX_BYTES)
    }
}
