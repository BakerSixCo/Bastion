package com.bastion.terminal.device

import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

/**
 * A BASTION phone is still a phone. On the S24+ (2026-11-30) "Hide other apps" hid the Samsung dialer and both
 * messaging apps, so normal calls and texts stopped working (emergency calls still went through Samsung's separate
 * emergency dialer). Source-level guard, like NetworkGuardTest: hiding and kiosk mode must keep the call, text and
 * contacts apps, and Home must offer Phone and Messages. The device side is checked by tools/phone-check.ps1.
 */
class PhoneAppsKeptTest {
    private val src = sequenceOf(File("src/main"), File("app/src/main")).first { it.isDirectory }

    private fun read(path: String) = src.walkTopDown().first { it.invariantSeparatorsPath.endsWith(path) }.readText()

    private fun body(source: String, signature: String): String {
        val start = source.indexOf(signature)
        assertTrue("missing $signature", start >= 0)
        val next = source.indexOf("\n    fun ", start + signature.length).let { if (it < 0) source.length else it }
        return source.substring(start, next)
    }

    @Test
    fun hidingKeepsThePhoneAppsAndBringsBackAnyAlreadyHidden() {
        val hide = body(read("device/DeviceManager.kt"), "fun hideOtherApps(")
        assertTrue("hideOtherApps must keep phoneApps(c)", Regex("""val keep = [^\n]*\+ phone\b""").containsMatchIn(hide))
        assertTrue("hideOtherApps must unhide phone apps an older version hid", "restorePhoneApps(c)" in hide)
    }

    @Test
    fun kioskAllowsThePhoneApps() {
        val dm = read("device/DeviceManager.kt")
        val kiosk = body(dm, "fun refreshKiosk(")
        assertTrue("kiosk allow-list must include phoneApps(c)", "phoneApps(c)" in kiosk)
        // The one other call is endLockTask's revoke (Android's exit from lock task, 12-11), restored by refreshKiosk.
        val end = body(dm, "fun endLockTask(")
        assertTrue("setLockTaskPackages only through refreshKiosk", dm.replace(end, "").split("setLockTaskPackages(").size == 2)
        assertTrue(
            "endLockTask only revokes, then restores through refreshKiosk",
            end.split("setLockTaskPackages(").size == 2 && "emptyArray())" in end && "refreshKiosk(activity)" in end,
        )
        assertTrue("kiosk must refresh before locking", "DeviceManager.refreshKiosk(activity)" in read("ui/DeviceCard.kt"))
        assertTrue("every start repairs phone apps an older version hid", "restorePhoneApps(c)" in kiosk)
        val restore = body(dm, "fun restorePhoneApps(")
        assertTrue("repair asks Android, not the wipeable record", "isApplicationHidden(admin(c), pkg)" in restore)
    }

    @Test
    fun knownPhoneAppsCoverSamsungAndGoogle() {
        val dm = read("device/DeviceManager.kt")
        listOf(
            "com.samsung.android.dialer", "com.samsung.android.messaging", "com.google.android.dialer",
            "com.google.android.apps.messaging",
        ).forEach { assertTrue("KNOWN_PHONE_APPS must list $it", "\"$it\"" in dm) }
    }

    @Test
    fun homeOffersPhoneAndMessages() {
        assertTrue("Home shows the Apps grid", "AppsGrid(" in read("ui/HomeScreen.kt"))
        val apps = read("ui/AppsGrid.kt")
        assertTrue("Phone tile opens the dialer", "Intent(Intent.ACTION_DIAL)" in apps)
        assertTrue("Messages tile opens the messaging app", "Intent.CATEGORY_APP_MESSAGING" in apps)
        assertTrue("Phone settings uses the kiosk-aware action",
            "KioskPolicy.phoneSettingsAction(kiosk)" in read("ui/SettingsScreen.kt") && "Text(\"Phone settings\")" in read("ui/SettingsScreen.kt"))
        val manifest = read("AndroidManifest.xml")
        assertTrue("manifest must query DIAL and SENDTO smsto", "android.intent.action.DIAL" in manifest && "smsto" in manifest)
    }
}
