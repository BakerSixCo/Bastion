package com.bastion.terminal.nav

import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File
import java.time.LocalDateTime
import java.time.ZoneId
import java.time.ZoneOffset

/** What the Sky tool says, for one northern and one southern night (times against USNO in SkyTest). */
class SkyReportTest {
    private fun at(y: Int, mo: Int, d: Int, h: Int, offsetHours: Int) =
        LocalDateTime.of(y, mo, d, h, 0).toInstant(ZoneOffset.ofHours(offsetHours)).toEpochMilli()

    @Test
    fun aNorthernNightNamesPolarisTheDipperTheMoonAndTheLight() {
        val r = SkyReport.build(at(2026, 12, 1, 22, -7), 43.6150, -116.2023, ZoneId.of("UTC-7"))
        val text = r.lines.joinToString("\n")
        assertTrue(text, r.lines[0].startsWith("North star (Polaris): ") && "° true (N" in r.lines[0] && "44° up" in r.lines[0])
        assertTrue(text, r.lines.any { it.startsWith("Big Dipper: ") } && r.lines.any { it.startsWith("Cassiopeia: ") })
        assertFalse("southern patterns are not listed in the north", r.lines.any { it.startsWith("Southern Cross") })
        assertTrue(text, r.lines.any { it.startsWith("Moon: ") && "% lit" in it })
        assertTrue("USNO: sunrise 07:58, sunset 17:09\n$text", r.lines.any { it.startsWith("Sunrise 07:5") && "sunset 17:0" in it || "sunset 17:1" in it })
        assertTrue(text, r.lines.any { it.startsWith("Twilight begins / ends: civil 07:2") })
        assertTrue("22:00 in December is night\n$text", r.lines.last() == "Night.")
    }

    @Test
    fun aSouthernNightHasNoPoleStarAndShowsTheCross() {
        val r = SkyReport.build(at(2026, 6, 21, 21, 10), -33.8688, 151.2093, ZoneId.of("UTC+10"))
        val text = r.lines.joinToString("\n")
        assertTrue(text, r.lines[0].startsWith("No bright star marks south. The south celestial pole is 180° true, 34° up."))
        assertTrue(text, r.lines.any { it.startsWith("Southern Cross: ") && "below the horizon" !in it })
        assertTrue(text, r.lines.any { it.startsWith("Pointers: ") })
        assertTrue(r.southern)
    }

    @Test
    fun aPatternAcrossNorthIsPlacedNorthNotSouth() {
        val p = SkyReport.Pattern("test", listOf(
            SkyReport.Dot("a", 350.0, 20.0, 2.0), SkyReport.Dot("b", 10.0, 20.0, 2.0)), listOf(0 to 1))
        assertTrue(SkyReport.where(p), SkyReport.where(p).startsWith("0° true (N)"))
    }

    @Test
    fun theSkyIsComputedNeverWrittenByTheModel() {
        val src = sequenceOf(File("src/main/java"), File("app/src/main/java")).first { it.isDirectory }.resolve("com/bastion/terminal")
        for (f in listOf("nav/Sky.kt", "nav/SkyReport.kt", "ui/SkyTool.kt")) {
            val t = src.resolve(f).readText()
            assertFalse("$f must not use the AI model", "LocalAi" in t || "LocalModel" in t || "generate(" in t)
        }
        assertTrue("limits are always shown", "SkyReport.LIMITS" in src.resolve("ui/SkyTool.kt").readText())
    }
}
