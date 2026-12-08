package com.bastion.terminal.ui

import com.bastion.terminal.map.Mgrs
import com.bastion.terminal.mesh.MeshBridge
import com.bastion.terminal.nav.Nav
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File
import java.time.Instant
import java.time.ZoneId

/**
 * The EMERGENCY position page (borrow-features trinity 2026-12-07, 3/3). Pass: the sent text is the current fix, in one
 * message within the radio limit, sent only on a tap; no fix is said plainly; nothing claims delivery or rescue.
 */
class PositionTextTest {
    private val boise = ZoneId.of("America/Boise")
    private val at = Instant.parse("2026-07-01T20:32:00Z").toEpochMilli()   // 14:32 MDT
    private val fix = Nav.Fix(43.6150, -116.2023, accuracyM = 7.6f, time = at)

    @Test
    fun currentFixMessageIsTheFixItself() {
        val grid = Mgrs.format(fix.lat, fix.lon)
        assertTrue(Regex("""^11T [A-Z]{2} \d{4} \d{4}$""").matches(grid))
        assertEquals(
            "HELP NEEDED at $grid / 43.61500N 116.20230W, accuracy 8 m, fix 14:32 MDT. Sent from BASTION.",
            PositionText.message(fix, ageMs = 5_000, zone = boise),
        )
    }

    @Test
    fun latitudeAndLongitudeReadBackToTheFix() {
        val rnd = java.util.Random(7)
        repeat(500) {
            val f = Nav.Fix(rnd.nextDouble() * 160 - 80, rnd.nextDouble() * 360 - 180, accuracyM = 5f, time = at)
            val m = Regex("""(\d+\.\d{5})([NS]) (\d+\.\d{5})([EW])""").find(PositionText.message(f, 1_000, boise))!!
            val lat = m.groupValues[1].toDouble() * if (m.groupValues[2] == "S") -1 else 1
            val lon = m.groupValues[3].toDouble() * if (m.groupValues[4] == "W") -1 else 1
            assertEquals(f.lat, lat, 0.0000051)
            assertEquals(f.lon, lon, 0.0000051)
        }
    }

    @Test
    fun oneWholeAsciiMessageWithinTheRadioLimit() {
        // Long cases: a 4-digit accuracy, a zone without a short name, the longest coordinates, last known.
        val odd = ZoneId.of("Asia/Kathmandu")
        listOf(
            Nav.Fix(-79.99999, -179.99999, accuracyM = 9_999f, time = at),
            Nav.Fix(83.99999, 179.99999, accuracyM = 150f, time = at),
            fix,
        ).forEach { f ->
            listOf(boise, odd).forEach { z ->
                val m = PositionText.message(f, ageMs = 3_600_000, zone = z)
                assertTrue("$m: ${MeshBridge.byteLength(m)} bytes", MeshBridge.byteLength(m) <= MeshBridge.MAX_BYTES)
                assertTrue("radio-only devices may not draw ° or ±: $m", m.all { it.code < 128 })
            }
        }
        // The usual case stays near the ~120-byte target.
        assertTrue(MeshBridge.byteLength(PositionText.message(fix, 3_600_000, boise)) <= 125)
    }

    @Test
    fun oldOrMissingFixIsSaidPlainly() {
        assertTrue(PositionText.message(fix, ageMs = HomeText.STALE_MS + 1, zone = boise).startsWith("HELP NEEDED. Last known position "))
        assertTrue(PositionText.message(fix, ageMs = null, zone = boise).startsWith("HELP NEEDED. Last known position "))
        assertEquals(PositionText.NO_FIX_MESSAGE, PositionText.message(null, null))
        assertFalse("no fix time is invented", PositionText.position(fix.copy(time = 0L), boise).contains("fix "))
        assertFalse("no accuracy is invented", PositionText.position(fix.copy(accuracyM = null), boise).contains("accuracy"))
    }

    @Test
    fun outsideTheGridStillGivesLatitudeAndLongitude() {
        assertEquals("85.00000N 10.00000E", PositionText.position(Nav.Fix(85.0, 10.0), boise))
        assertEquals(listOf("33.86880° S", "151.20930° E"), PositionText.latLonLines(-33.8688, 151.2093))
    }

    @Test
    fun neverClaimsDeliveryOrRescue() {
        listOf(PositionText.message(fix, 1_000, boise), PositionText.NO_FIX_MESSAGE, PositionText.HANDED).forEach { m ->
            listOf("rescue", "delivered", "on the way", "coming", "sent to").forEach { w ->
                assertFalse("\"$w\" in: $m", m.lowercase().contains(w))
            }
        }
        assertTrue(PositionText.HANDED.contains("cannot tell whether anyone receives it"))
        assertEquals("This may reach no one. It does not call rescue.", PositionText.NOT_RESCUE)
    }

    /** Source checks like HomeLayoutTest: Compose UI tests need a library that is not on the PC yet. */
    @Test
    fun pageIsWiredAndSendsOnlyOnATap() {
        val src = sequenceOf(File("src/main"), File("app/src/main")).first { it.isDirectory }
        fun read(path: String) = src.walkTopDown().first { it.invariantSeparatorsPath.endsWith(path) }.readText()
        val emergency = read("ui/EmergencyScreen.kt")
        assertTrue("EMERGENCY opens the page", "onClick = { showPosition = true }" in emergency &&
            "PositionScreen(onClose = { showPosition = false })" in emergency)
        val page = read("ui/PositionScreen.kt")
        assertEquals("one send, in a button's onClick", 1, Regex("""MeshBridge\.share\(""").findAll(page).count())
        assertTrue("onClick = { note = if (MeshBridge.share(ctx, message))" in page)
        assertTrue("the user sees the text before sending", "Text(\"Message: \$message\"" in page)
        assertTrue("says it is not a rescue call", "Text(PositionText.NOT_RESCUE" in page && "Text(PositionText.REAL_RESCUE" in page)
        assertTrue("says when Meshtastic is missing", "Text(PositionText.NO_MESHTASTIC" in page)
        assertFalse("nothing is stored", Regex("""getSharedPreferences|openFileOutput|FileOutputStream""").containsMatchIn(page))
    }
}
