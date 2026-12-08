package com.bastion.terminal.device

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

/**
 * The app store and the user's own apps (owner 11-30: "We need a way to download apps too"; Phone and Messages are
 * defaults, "we should be able to add additional"). Source-level guard, like [PhoneAppsKeptTest]: F-Droid is a kit
 * companion (never hidden, allowed in kiosk), kiosk allows Android's install screen (the S24+ was locked 12-01), the
 * apps the user adds are never hidden and are allowed in kiosk, and the kit pins F-Droid to a versioned official file.
 */
class AppStoreKeptTest {
    private val src = sequenceOf(File("src/main"), File("app/src/main")).first { it.isDirectory }

    private fun read(path: String) = src.walkTopDown().first { it.invariantSeparatorsPath.endsWith(path) }.readText()

    private fun body(source: String, signature: String): String {
        val start = source.indexOf(signature)
        assertTrue("missing $signature", start >= 0)
        val next = source.indexOf("\n    fun ", start + signature.length).let { if (it < 0) source.length else it }
        return source.substring(start, next)
    }

    @Test
    fun fdroidIsAKeptCompanion() {
        assertEquals("org.fdroid.fdroid", DeviceManager.FDROID)
        assertTrue("F-Droid is a companion (never hidden, allowed in kiosk)", DeviceManager.FDROID in DeviceManager.COMPANIONS)
        val dm = read("device/DeviceManager.kt")
        assertTrue("kiosk must allow Android's install screen", "\"com.google.android.packageinstaller\"" in dm)
        assertTrue("Home's apps include F-Droid", "listOf(DeviceManager.FDROID)" in read("ui/AppsGrid.kt"))
        assertTrue("manifest must query F-Droid", "<package android:name=\"org.fdroid.fdroid\" />" in read("AndroidManifest.xml"))
    }

    /** Owner 12-08 "Yes": the Red Cross first-aid app on Home when installed, kept and allowed in kiosk like a companion. */
    @Test
    fun redCrossFirstAidIsAKeptCompanion() {
        val pkgs = com.bastion.terminal.ui.RED_CROSS_FIRST_AID
        assertEquals(listOf("com.cube.arc.fa", "com.cube.gdpc.fa"), pkgs)
        assertTrue("on Home when installed", pkgs in com.bastion.terminal.ui.COMPANION_APPS)
        pkgs.forEach {
            assertTrue("$it never hidden, allowed in kiosk", it in DeviceManager.COMPANIONS)
            assertEquals("BASTION grants it nothing", emptyList<String>(), DeviceManager.COMPANIONS[it])
            assertTrue("manifest must query $it", "<package android:name=\"$it\" />" in read("AndroidManifest.xml"))
        }
        assertTrue("not a kit app: Settings lists it only once installed",
            "if (choices == RED_CROSS_FIRST_AID && pkg == null) return@forEach" in read("ui/SettingsScreen.kt"))
        assertTrue("the setup step says it needs a Google account", "so it needs a Google account" in read("ui/SetupGuide.kt"))
    }

    @Test
    fun addedAppsAreNeverHiddenAndAllowedInKiosk() {
        val dm = read("device/DeviceManager.kt")
        assertTrue("kiosk allow-list includes the added apps", "addedApps(c)" in body(dm, "fun refreshKiosk("))
        val hide = body(dm, "fun hideOtherApps(")
        assertTrue("hiding keeps the added apps", Regex("""val keep = [^\n]*\+ addedApps\(c\)""").containsMatchIn(hide))
        assertTrue("adding brings back an app BASTION hid", "setApplicationHidden(admin(c), pkg, false)" in body(dm, "fun addApp("))
        assertTrue("hidden apps are found from Android, not only the wipeable record",
            "isApplicationHidden(admin(c), pkg)" in body(dm, "fun addableApps("))
        assertTrue("the list has its own prefs file", "getSharedPreferences(\"added_apps\"" in dm)
        assertTrue("the wipe erases the list", "added_apps" !in com.bastion.terminal.security.AppLock.KEEP_PREFS)
        val apps = read("ui/AppsGrid.kt")
        assertTrue("Home offers Add app", "Tile(\"Add app\"" in apps && "DeviceManager.addApp(ctx, pkg)" in apps)
        assertTrue("an added app can be removed (edit mode), through DeviceManager unless a test gives its own list",
            "source.remove(ctx, pkg)" in apps && "val remove: (Context, String) -> String = DeviceManager::removeApp" in apps)
    }

    @Test
    fun kitPinsTheOfficialVersionedFdroid() {
        val manifest = sequenceOf(File("../../tools/kit-manifest.json"), File("../tools/kit-manifest.json"), File("tools/kit-manifest.json"))
            .first { it.isFile }.readText()
        val item = Regex("""\{[^{}]*"id": "app-fdroid"[^{}]*\}""").find(manifest)?.value
        assertTrue("kit manifest has app-fdroid", item != null)
        assertTrue("versioned file from f-droid.org/repo", Regex(""""url": "https://f-droid\.org/repo/org\.fdroid\.fdroid_\d+\.apk"""").containsMatchIn(item!!))
        assertTrue("pinned SHA-256", Regex(""""sha256": "[0-9a-f]{64}"""").containsMatchIn(item))
        assertTrue("in the usual kit", "\"default\": true" in item)
        assertTrue("records F-Droid's published signing certificate", "43238d512c1e5eb2d6569f4a3afbf5523418b82e0a3ed1552770abb9a9c9ccab" in item)
    }
}
