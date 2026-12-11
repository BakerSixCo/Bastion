package com.bastion.terminal.nav

import com.bastion.terminal.mesh.MeshAutoResponder
import com.bastion.terminal.mesh.MeshBridge
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class GpsReadingTest {
    private val first = Nav.Fix(43.615, -116.2023, elapsedMs = 1000)

    @Test fun turnsOffAndBackOnWithoutReusingTheLastFix() {
        val ready = GpsReading(enabled = true, permitted = true).withFix(first)
        assertEquals(GpsReading.Status.FIX, ready.status)
        assertEquals(first, ready.fix)

        val off = ready.withAvailability(enabled = false, permitted = true)
        assertEquals(GpsReading.Status.OFF, off.status)
        assertEquals("Location is off", off.status.notice)
        assertNull(off.fix)
        assertEquals(first, off.lastFix)
        assertEquals(off, off.withFix(first))

        val waiting = off.withAvailability(enabled = true, permitted = true)
        assertEquals(GpsReading.Status.WAITING, waiting.status)
        assertNull(waiting.fix)
        val next = first.copy(elapsedMs = 2000)
        assertEquals(GpsReading.Status.FIX, waiting.withFix(next).status)
        assertEquals(next, waiting.withFix(next).fix)
    }

    @Test fun offTakesPrecedenceOverMissingPermission() {
        val off = GpsReading(enabled = false, permitted = false)
        assertEquals(GpsReading.Status.OFF, off.status)
        assertEquals(GpsReading.Status.NO_PERMISSION, off.withAvailability(true, false).status)
    }

    @Test fun navNoticesFitInOnePacket() {
        val off = MeshAutoResponder.navigationLocationNote(GpsReading.Status.OFF)!!
        val waiting = MeshAutoResponder.navigationLocationNote(GpsReading.Status.WAITING)!!
        assertTrue(off.startsWith("Location is off"))
        assertTrue(off.contains("Android Location settings"))
        assertTrue(waiting.contains("several minutes outdoors under open sky"))
        assertNull(MeshAutoResponder.navigationLocationNote(GpsReading.Status.FIX))
        for (notice in listOf(off, waiting)) {
            val reply = MeshAutoResponder.navigationReply(notice)
            val withTarget = MeshAutoResponder.navigationReply("Alpha: at 43.61500, -116.20230, seen 5 s ago.", notice)
            for (packet in listOf(reply, withTarget)) {
                assertTrue(packet.startsWith("NAV: "))
                assertTrue(packet.contains(notice))
                assertTrue(MeshBridge.byteLength(packet) <= MeshBridge.MAX_BYTES)
            }
            assertTrue(withTarget.contains("Alpha:"))
        }
    }
}
