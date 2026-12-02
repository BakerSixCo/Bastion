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
        "background" to "@drawable/ic_launcher_background",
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
            val icon = root(File(res, "mipmap-anydpi/$name.xml"))
            assertEquals("adaptive-icon", icon.tagName)
            for ((tag, resource) in layers) {
                val entries = icon.getElementsByTagName(tag)
                assertEquals(1, entries.length)
                assertEquals(resource, (entries.item(0) as Element).getAttributeNS(android, "drawable"))
            }
            assertEquals(0, icon.getElementsByTagNameNS("*", "text").length)
        }
        for (name in listOf("ic_launcher_background", "ic_launcher_foreground",
            "ic_launcher_monochrome", "ic_stat_bastion")) {
            val layer = root(File(res, "drawable/$name.xml"))
            assertEquals(0, layer.getElementsByTagNameNS("*", "text").length)
        }
    }

    private fun vector(name: String, size: Int): Element {
        val layer = root(File(res, "drawable/$name.xml"))
        assertEquals("vector", layer.tagName)
        assertEquals("${size}dp", layer.getAttributeNS(android, "width"))
        assertEquals("${size}dp", layer.getAttributeNS(android, "height"))
        assertEquals(size.toDouble(), layer.getAttributeNS(android, "viewportWidth").toDouble(), 0.0)
        assertEquals(size.toDouble(), layer.getAttributeNS(android, "viewportHeight").toDouble(), 0.0)
        return layer
    }

    private fun paths(layer: Element): List<Element> {
        val paths = layer.getElementsByTagName("path")
        assertTrue(paths.length > 0)
        return (0 until paths.length).map { paths.item(it) as Element }
    }

    private fun points(path: Element): List<List<Double>> {
        val data = path.getAttributeNS(android, "pathData")
        assertTrue("Expected absolute line and cubic curve commands: $data", data.all {
            it.isDigit() || it.isWhitespace() || it in "MCLZ,.-"
        })
        val numbers = Regex("""-?\d+(?:\.\d+)?""")
        val coordinates = numbers.findAll(data).map { it.value.toDouble() }.toList()
        assertTrue(coordinates.size >= 6 && coordinates.size % 2 == 0)
        return coordinates.chunked(2)
    }

    @Test
    fun launcherEmblemsFitTheSafeCircle() {
        val foreground = paths(vector("ic_launcher_foreground", 108))
        val mono = paths(vector("ic_launcher_monochrome", 108))
        val foregroundGeometry = foreground.map { it.getAttributeNS(android, "pathData") }.toSet()
        assertTrue(mono.all { it.getAttributeNS(android, "pathData") in foregroundGeometry })
        assertTrue(mono.all { it.getAttributeNS(android, "fillColor") == "#FFFFFF" })
        for (path in foreground + mono) {
            for ((x, y) in points(path)) {
                assertTrue("Point ($x, $y) is outside the safe circle", hypot(x - 54, y - 54) <= 33)
            }
        }
    }

    @Test
    fun backgroundIsAFullBleedLayeredVector() {
        val background = paths(vector("ic_launcher_background", 108))
        assertTrue(background.size > 1)
        assertEquals(
            setOf(listOf(0.0, 0.0), listOf(108.0, 0.0), listOf(108.0, 108.0), listOf(0.0, 108.0)),
            points(background.first()).toSet(),
        )
        for (path in background) {
            assertTrue(points(path).all { (x, y) -> x in 0.0..108.0 && y in 0.0..108.0 })
        }
    }

    @Test
    fun notificationIsAnInsetWhiteSilhouetteOnTransparent() {
        val icon = vector("ic_stat_bastion", 24)
        val paths = paths(icon)
        assertEquals(paths.size, icon.getElementsByTagName("*").length)
        for (path in paths) {
            assertEquals("#FFFFFF", path.getAttributeNS(android, "fillColor"))
            assertTrue(points(path).all { (x, y) -> x in 1.0..23.0 && y in 1.0..23.0 })
        }
    }
}
