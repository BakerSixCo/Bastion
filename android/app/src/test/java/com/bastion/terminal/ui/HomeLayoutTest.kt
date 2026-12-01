package com.bastion.terminal.ui

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

/**
 * The Home review's rules (`docs/home-review-2026-12-01.md`, `nav-home-1`), checked in the source like
 * NetworkGuardTest: Compose UI tests need a library that is not on the PC yet. Device behaviour is checked on the S24+.
 */
class HomeLayoutTest {
    private val src = sequenceOf(File("src/main"), File("app/src/main")).first { it.isDirectory }
    private fun read(path: String) = src.walkTopDown().first { it.invariantSeparatorsPath.endsWith(path) }.readText()

    @Test
    fun barHasExactlyFiveDestinationsAndAGear() {
        val app = read("ui/BastionApp.kt")
        assertEquals("five top-level destinations", "private enum class Tab { HOME, ASK, MAP, MESH, LIBRARY }",
            Regex("""private enum class Tab \{[^}]*\}""").find(app)?.value)
        assertTrue("gear opens Settings", "Icon(Icons.Filled.Settings, contentDescription = \"Settings\")" in app && "settings = true" in app)
        assertTrue("gear in the top app bar upright", "TopAppBar(title = { Text(title) }, actions = { gear() })" in app)
        assertTrue("gear heads the rail sideways", "NavigationRail(header = { gear() })" in app)
        assertTrue("Mesh is not shown as email", "Icons.Filled.Email" !in app && "BastionIcons.Forum" in app)
    }

    @Test
    fun homeIsFieldFirstAndHoldsNoSettings() {
        val home = read("ui/HomeScreen.kt")
        val order = listOf("EmergencySection(", "StatusLine(", "AppsGrid(", "PositionCard(", "MeshCard(", "QuickAsk(")
            .map { home.indexOf("        $it") }
        assertTrue("Home order: emergency, status, apps, position, mesh, ask: $order", order.all { it >= 0 } && order == order.sorted())
        listOf("DeviceCard(", "SecurityCard(", "LocalAiCard(", "ZimCard(", "ScreenCard(", "SetupCard(", "ACTION_SETTINGS",
            "v0.1", "Open” only launches").forEach { assertFalse("Home must not contain $it", it in home) }
        assertTrue("no approved guides is said plainly", "No approved emergency guides yet." in home)
    }

    @Test
    fun settingsHoldsSetupAndAsksThePinForTheDeviceManager() {
        val settings = read("ui/SettingsScreen.kt")
        listOf("SetupCard(", "LocalAiCard()", "ZimCard()", "SecurityCard()", "ScreenCard()", "DeviceCard()", "AboutCard()",
            "Text(\"Phone settings\")").forEach { assertTrue("Settings must contain $it", it in settings) }
        val gate = settings.substring(settings.indexOf("AdminGate {"), settings.indexOf("Section(\"Storage\")"))
        assertTrue("device-manager controls sit behind the PIN gate", "DeviceCard()" in gate)
        assertTrue("the gate never wipes", "AppLock.confirm(ctx, pin)" in settings && "AppLock.submit" !in settings)
        assertFalse("only one thing is called Settings", Regex("""Text\("Settings"\)""").findAll(settings).count() > 1)
    }

    @Test
    fun homeButtonReturnsToHome() {
        assertTrue("singleTask, like a launcher", "android:launchMode=\"singleTask\"" in read("AndroidManifest.xml"))
        assertTrue("Home press resets to Home", "intent.hasCategory(Intent.CATEGORY_HOME)" in read("MainActivity.kt"))
    }

    @Test
    fun appsRemoveOnlyInEditMode() {
        val apps = read("ui/AppsGrid.kt")
        assertTrue("remove only while editing", "if (editing && tile.removable)" in apps)
        assertTrue("a tap does nothing while editing", "if (editing) return@Tile" in apps)
    }
}
