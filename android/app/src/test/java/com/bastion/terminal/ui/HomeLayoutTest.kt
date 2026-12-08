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
        assertTrue("gear in the top app bar upright, the title a heading",
            "TopAppBar(title = { Text(title, Modifier.semantics { heading() }) }, actions = { gear() })" in app)
        assertTrue("the bars' space is used up, so imePadding adds only the keyboard", "Row(Modifier.padding(pad).consumeWindowInsets(pad))" in app)
        assertTrue("removing offers Undo", "actionLabel = \"Undo\"" in app && "SnackbarResult.ActionPerformed) undo()" in app)
        assertTrue("gear heads the rail sideways", "NavigationRail(header = { gear() })" in app)
        assertTrue("Mesh is not shown as email", "Icons.Filled.Email" !in app && "BastionIcons.Forum" in app)
        assertFalse("a labelled destination is announced once, not twice", "Icon(icon, contentDescription = name)" in app)
        assertTrue("Back returns to Home from the other destinations", "BackHandler(enabled = tab != Tab.HOME) { tab = Tab.HOME }" in app)
        assertTrue("the rail scrolls, so no destination is cut off sideways",
            Regex("""NavigationRail\(header = \{ gear\(\) \}\) \{\s*(//[^\n]*\s*)*Column\(Modifier\.verticalScroll\(""").containsMatchIn(app))
    }

    @Test
    fun homeIsFieldFirstAndHoldsNoSettings() {
        val home = read("ui/HomeScreen.kt")
        val order = listOf("EmergencySection(", "StatusLine(", "AppsGrid(", "PositionCard(", "MeshCard(", "QuickAsk(")
            .map { home.indexOf("        $it") }
        assertTrue("Home order: emergency, status, apps, position, mesh, ask: $order", order.all { it >= 0 } && order == order.sorted())
        listOf("DeviceCard(", "SecurityCard(", "LocalAiCard(", "ZimCard(", "ScreenCard(", "SetupCard(", "ACTION_SETTINGS",
            "v0.1", "Open” only launches").forEach { assertFalse("Home must not contain $it", it in home) }
        // No step-by-step guide ships yet: Home says what EMERGENCY opens, and stays field-first (no tiles on Home).
        assertTrue("Home says what the button opens", "g.isEmpty() -> Text(GuideText.HOME_LINE" in home)
        assertFalse("the tiles live behind EMERGENCY, not on Home", "TileRow(" in home)
        val emergency = read("ui/EmergencyScreen.kt")
        assertTrue("the EMERGENCY screen shows the official emergency tiles",
            "TileRow(pair) { onGuideTopic(it.name) }" in emergency && "onGuideTopic(\"\")" in emergency)
        assertTrue("and says plainly when the pages cannot be read", "GuideText.NO_FLOWS} \${GuideText.LOAD_FAILED}" in emergency)
        assertTrue("the app wires the tiles to Guides", "onGuideTopic = { name -> guideTopic = name; emergency = false" in read("ui/BastionApp.kt"))
        // Guides replace Ask (owner 12-07): nothing on the phone answers questions, so no button promises one.
        assertFalse("Home's box searches the library", "\"Ask a question\"" in home)
        assertFalse("Mesh's button searches the library", "Text(\"Ask AI\")" in read("ui/MeshScreen.kt"))
        assertTrue("an old grid is headed as last known", "HomeText.positionTitle(p)" in home)
        assertTrue("mesh is not called quiet before the inbox is read", "HomeText.MESH_CHECKING" in home)
        assertEquals("the keyboard never covers Quick Ask (both layouts)", 2, Regex("""fillMaxSize\(\)\.imePadding\(\)\.verticalScroll""").findAll(home).count())
        assertTrue("adjustResize, so Android sends the keyboard's size", "android:windowSoftInputMode=\"adjustResize\"" in read("AndroidManifest.xml"))
        assertTrue("a grid can be copied, with its age when old", "HomeText.gridToCopy(p)" in home && "Text(\"Copy grid\")" in home)
        assertTrue("location is asked for the way Android requires", "rememberLocationAsk(" in home)
    }

    @Test
    fun settingsHoldsSetupAndAsksThePinForTheDeviceManager() {
        val settings = read("ui/SettingsScreen.kt")
        listOf("SetupCard(", "LocalAiCard()", "ZimCard()", "SecurityCard()", "ScreenCard()", "DeviceCard()", "AboutCard()",
            "Text(\"Phone settings\")").forEach { assertTrue("Settings must contain $it", it in settings) }
        val gate = settings.substring(settings.indexOf("AdminGate {"), settings.indexOf("Section(\"Storage\")"))
        assertTrue("device-manager controls sit behind the PIN gate", "DeviceCard()" in gate)
        assertTrue("the gate never wipes", "AppLock.confirm(ctx, pin)" in settings && "AppLock.submit" !in settings)
        assertTrue("without an app PIN, the phone's screen lock guards it",
            "AdminGateKind.of(com.bastion.terminal.security.AppLock.hasAppPin(ctx), screenLockSet(ctx))" in settings &&
                "DEVICE_CREDENTIAL" in settings)
        assertTrue("the Settings title is a heading", "title = { Text(\"Settings\", Modifier.semantics { heading() }) }" in settings)
        assertFalse("only one thing is called Settings", Regex("""Text\("Settings"\)""").findAll(settings).count() > 1)
        val phone = settings.substring(settings.indexOf("private fun PhoneSettingsCard()"))
        assertTrue("Phone settings is said to be Android's, in its own section",
            "Section(\"Phone\")" in settings && "Android's own settings" in phone.substringBefore("private val KIT_NAMES"))
        listOf("ui/SettingsScreen.kt", "ui/DeviceCard.kt", "ui/LockUi.kt", "ui/SetupGuide.kt").forEach {
            assertFalse("$it: state is an icon and a spoken word, not a ● glyph", "\"● \"" in read(it))
        }
    }

    /** Setup moved to Settings (nav-home-1): no screen may still send the user to Home for it (S24+ screen tour 12-01). */
    @Test
    fun setupIsNeverSaidToBeOnHome() {
        val stale = Regex("""(On Home, under|on the Home tab|see Home\)|add one on Home|Import a model on Home)""")
        val hits = src.walkTopDown().filter { it.extension == "kt" }.flatMap { f ->
            stale.findAll(f.readText()).map { "${f.name}: ${it.value}" }
        }.toList()
        assertTrue("say Settings instead: $hits", hits.isEmpty())
    }

    @Test
    fun homeButtonReturnsToHome() {
        assertTrue("singleTask, like a launcher", "android:launchMode=\"singleTask\"" in read("AndroidManifest.xml"))
        assertTrue("Home press resets to Home", "intent.hasCategory(Intent.CATEGORY_HOME)" in read("MainActivity.kt"))
        assertTrue("no dark system scrim under the light scheme (S24+ 12-01)", "window.isNavigationBarContrastEnforced = false" in read("ui/Theme.kt"))
    }

    @Test
    fun appsRemoveOnlyInEditMode() {
        val apps = read("ui/AppsGrid.kt")
        assertTrue("remove only while editing", "if (editing && tile.removable)" in apps)
        assertTrue("a tap does nothing while editing", "if (editing) return@Tile" in apps)
        assertTrue("and the tile says so (disabled) to a screen reader", "enabled = !editing" in apps)
        assertTrue("Back leaves edit mode", "BackHandler(enabled = editing) { editing = false }" in apps)
        assertTrue("Messages is not shown as email", "Icons.Filled.Email" !in apps)
        assertTrue("Undo puts the app back", "onUndoable(source.remove(ctx, pkg)) { source.add(ctx, pkg); tick++ }" in apps &&
            "val remove: (Context, String) -> String = DeviceManager::removeApp" in apps)
    }
}
