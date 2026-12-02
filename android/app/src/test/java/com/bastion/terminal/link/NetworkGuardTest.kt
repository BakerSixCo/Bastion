package com.bastion.terminal.link

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

/**
 * BASTION declares INTERNET for exactly one thing: the loopback connection to
 * the Meshtastic app's local TAK server. Android cannot enforce "loopback
 * only", so this test does: it fails the build if network APIs appear
 * anywhere but link/TakClient.kt, or if that file could reach another host.
 */
class NetworkGuardTest {
    private val src = sequenceOf(File("src/main/java"), File("app/src/main/java")).first { it.isDirectory }

    /**
     * Every source set that can reach an APK (gap plan 3.1 point 4, 2026-12-01): main and any build-type or flavour
     * folder. Test-only network code (the PC simulator over TCP) lives in src/test, which never reaches an APK.
     */
    private val apkSources: List<File> = src.parentFile.parentFile.listFiles().orEmpty()
        .filter { it.isDirectory && it.name != "test" && !it.name.startsWith("androidTest") && !it.name.startsWith("test") }
        .flatMap { listOf(File(it, "java"), File(it, "kotlin")) }
        .filter { it.isDirectory }

    private val networkApis = listOf(
        "java.net.", "javax.net.", "HttpURLConnection", "HttpsURLConnection", "okhttp", "OkHttp",
        "Socket(", "ServerSocket", "DatagramSocket", "URL(", "openConnection", "WebView", "ktor", "retrofit",
    )

    @Test
    fun networkCodeLivesOnlyInTakClient() {
        val offenders = apkSources.asSequence().flatMap { it.walkTopDown() }.filter { it.isFile && it.extension in setOf("kt", "java") }
            .filterNot { it.invariantSeparatorsPath.endsWith("link/TakClient.kt") }
            .flatMap { f ->
                // MapLibreHost may name MapLibre's HTTP client (to disable it) and nothing else (gap plan 2.5).
                val allowed = if (f.invariantSeparatorsPath.endsWith("map/MapLibreHost.kt")) setOf("okhttp", "OkHttp") else emptySet()
                networkApis.filter { it !in allowed && f.readText().contains(it) }.map { "${f.name}: $it" }
            }
            .toList()
        assertEquals("network API used outside link/TakClient.kt", emptyList<String>(), offenders)
    }

    /** Gap plan 2.5: MapLibre links OkHttp; BASTION turns it off in one file and never hands it a web address. */
    @Test
    fun mapLibreIsOfflineAndItsHttpClientRefusesEverything() {
        val hosts = apkSources.flatMap { it.walkTopDown().filter { f -> f.isFile && f.name == "MapLibreHost.kt" }.toList() }
        if (hosts.isEmpty()) return // no MapLibre in this tree
        val text = hosts.single().readText()
        assertTrue("MapLibre told it is offline", "MapLibre.setConnected(false)" in text)
        assertTrue("its HTTP client is replaced", "HttpRequestUtil.setOkHttpClient(" in text)
        assertTrue("every request is refused", Regex("""Interceptor \{[^}]*throw IOException""").containsMatchIn(text))
        assertFalse("no other OkHttp use", "newCall(" in text || ".url(" in text)
        val others = apkSources.flatMap { it.walkTopDown().toList() }.filter { it.isFile && it.extension == "kt" && it.name != "MapLibreHost.kt" }
            .filter { "HttpRequestUtil" in it.readText() || "MapLibre.setConnected(true" in it.readText() }
        assertEquals("only MapLibreHost touches MapLibre's network switches", emptyList<File>(), others)
    }

    /** No web address in any map code string (styles, sources, glyphs): only local schemes (MapStyle.isLocalOnly). */
    @Test
    fun mapCodeNamesNoWebAddress() {
        val literal = Regex(""""[^"\n]*https?://[^"\n]*"""")
        val offenders = apkSources.flatMap { it.walkTopDown().toList() }
            .filter { it.isFile && it.extension == "kt" && "/map/" in it.invariantSeparatorsPath }
            .flatMap { f -> f.readLines().filter { l -> !l.trimStart().startsWith("*") && !l.trimStart().startsWith("//") && literal.containsMatchIn(l) }.map { "${f.name}: ${it.trim()}" } }
        assertEquals(emptyList<String>(), offenders)
    }

    @Test
    fun everyApkSourceSetIsScanned() {
        val names = apkSources.map { it.parentFile.name }.toSet()
        assertTrue("main is scanned", "main" in names)
        assertFalse("test sources may hold the simulator client", names.any { it.startsWith("test") || it.startsWith("androidTest") })
    }

    @Test
    fun takClientCanOnlyReachThisPhone() {
        val text = src.walkTopDown().first { it.invariantSeparatorsPath.endsWith("link/TakClient.kt") }.readText()
        assertTrue("must connect to a literal 127.0.0.1", text.contains("byteArrayOf(127, 0, 0, 1)"))
        assertTrue(text.contains("TakConfig.requireLoopback(config.host)"))
        // No name lookups and no other address constructors.
        assertFalse(text.contains("getByName"))
        assertFalse(text.contains("getAllByName"))
        assertEquals(1, text.split("InetSocketAddress(").size - 1)
    }

    @Test
    fun configRejectsNonLoopbackHosts() {
        TakConfig.requireLoopback("127.0.0.1")
        TakConfig.requireLoopback("localhost")
        for (bad in listOf("192.168.1.5", "example.com", "10.0.2.2", "0.0.0.0", "")) {
            assertTrue(runCatching { TakConfig.requireLoopback(bad) }.isFailure)
        }
    }
}
