package com.bastion.terminal.ui

import java.io.File
import javax.xml.parsers.DocumentBuilderFactory
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import org.w3c.dom.Element
import kotlin.math.hypot

class AppIconTest {
    private val src = sequenceOf(File("src/main"), File("app/src/main")).first { it.isDirectory }
    private val android = "http://schemas.android.com/apk/res/android"
    private val res = File(src, "res")
    private val layers = mapOf(
        "background" to "@color/ic_launcher_background",
        "foreground" to "@drawable/ic_launcher_foreground",
        "monochrome" to "@drawable/ic_launcher_monochrome",
    )

    private fun root(file: File): Element {
        val factory = DocumentBuilderFactory.newInstance().apply { isNamespaceAware = true }
        return factory.newDocumentBuilder().parse(file).documentElement
    }

    @Test
    fun applicationNamesBothAdaptiveIcons() {
        val manifest = root(File(src, "AndroidManifest.xml"))
        val application = manifest.getElementsByTagName("application").item(0) as Element
        assertEquals("@mipmap/ic_launcher", application.getAttributeNS(android, "icon"))
        assertEquals("@mipmap/ic_launcher_round", application.getAttributeNS(android, "roundIcon"))
    }

    @Test
    fun adaptiveIconsUseAllThreeLayersAndContainNoTextElements() {
        for (name in listOf("ic_launcher", "ic_launcher_round")) {
            val icon = root(File(res, "mipmap-anydpi-v26/$name.xml"))
            assertEquals("adaptive-icon", icon.tagName)
            for ((tag, resource) in layers) {
                val entries = icon.getElementsByTagName(tag)
                assertEquals(1, entries.length)
                assertEquals(resource, (entries.item(0) as Element).getAttributeNS(android, "drawable"))
            }
            assertEquals(0, icon.getElementsByTagNameNS("*", "text").length)
        }
        for (name in listOf("foreground", "monochrome")) {
            val layer = root(File(res, "drawable/ic_launcher_$name.xml"))
            assertEquals(0, layer.getElementsByTagNameNS("*", "text").length)
        }
        val background = root(File(res, "values/ic_launcher_background.xml"))
        assertEquals(0, background.getElementsByTagNameNS("*", "text").length)
    }

    @Test
    fun polygonLayersShareTheSafeZoneGeometry() {
        val foreground = root(File(res, "drawable/ic_launcher_foreground.xml"))
        val monochrome = root(File(res, "drawable/ic_launcher_monochrome.xml"))
        val paths = foreground.getElementsByTagName("path")
        val monoPaths = monochrome.getElementsByTagName("path")
        assertTrue(paths.length > 0)
        assertEquals(paths.length, monoPaths.length)
        for (layer in listOf(foreground, monochrome)) {
            assertEquals("vector", layer.tagName)
            assertEquals(108.0, layer.getAttributeNS(android, "viewportWidth").toDouble(), 0.0)
            assertEquals(108.0, layer.getAttributeNS(android, "viewportHeight").toDouble(), 0.0)
        }
        val numbers = Regex("""-?\d+(?:\.\d+)?""")
        for (index in 0 until paths.length) {
            val path = (paths.item(index) as Element).getAttributeNS(android, "pathData")
            assertEquals(path, (monoPaths.item(index) as Element).getAttributeNS(android, "pathData"))
            assertTrue("Only absolute polygon commands are expected: $path", path.all {
                it.isDigit() || it.isWhitespace() || it in "MLZ,.-"
            })
            val coordinates = numbers.findAll(path).map { it.value.toDouble() }.toList()
            assertTrue(coordinates.size >= 6 && coordinates.size % 2 == 0)
            for ((x, y) in coordinates.chunked(2)) {
                assertTrue("Vertex ($x, $y) is outside the safe circle", hypot(x - 54, y - 54) <= 33)
            }
        }
    }
}
