package com.bastion.terminal.device

import android.Manifest
import android.app.PendingIntent
import android.app.admin.DeviceAdminReceiver
import android.app.admin.DevicePolicyManager
import android.content.BroadcastReceiver
import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.content.pm.PackageInstaller
import android.content.pm.PackageManager
import android.location.LocationManager
import android.net.Uri
import android.os.Build
import android.provider.Telephony
import android.telecom.TelecomManager
import android.util.Log
import androidx.annotation.ChecksSdkIntAtLeast
import com.bastion.terminal.BuildConfig
import com.bastion.terminal.device.KitApkPins.Companion.hex
import java.io.File
import java.security.DigestInputStream
import java.security.MessageDigest

/** Android requires a receiver for a device-owner app; BASTION needs no callbacks from it. */
class BastionAdmin : DeviceAdminReceiver()

/**
 * BASTION as the phone's **device manager** (Android "device owner"; owner
 * decision 2026-11-22). On a dedicated, factory-reset phone the PC setup tool
 * gives BASTION this role once. BASTION can then:
 *  - install and update the companion apps from the kit folder with no prompts,
 *  - grant the permissions it and they need with no tap-through screens,
 *  - be the home screen, and lock the phone to BASTION and its companions.
 *
 * Without the role every function here is a no-op that says so — BASTION
 * works as an ordinary app on an ordinary phone. Nothing here downloads
 * anything: apps are installed only from files already on the phone.
 */
object DeviceManager {
    private const val TAG = "BastionDevice"

    /** Companion apps BASTION manages, with the permissions each needs to do its job. */
    val COMPANIONS: Map<String, List<String>> = mapOf(
        "com.geeksville.mesh" to listOf(
            Manifest.permission.BLUETOOTH_CONNECT, Manifest.permission.BLUETOOTH_SCAN,
            Manifest.permission.ACCESS_FINE_LOCATION, Manifest.permission.ACCESS_COARSE_LOCATION,
            Manifest.permission.POST_NOTIFICATIONS, "android.permission.ACCESS_LOCAL_NETWORK",
            "android.permission.NEARBY_WIFI_DEVICES",
        ),
        "com.atakmap.app.civ" to listOf(
            Manifest.permission.ACCESS_FINE_LOCATION, Manifest.permission.ACCESS_COARSE_LOCATION,
            Manifest.permission.POST_NOTIFICATIONS, Manifest.permission.READ_EXTERNAL_STORAGE,
            Manifest.permission.WRITE_EXTERNAL_STORAGE, "android.permission.ACCESS_LOCAL_NETWORK",
            Manifest.permission.CAMERA, Manifest.permission.RECORD_AUDIO,
        ),
        "org.kiwix.kiwixmobile" to listOf(Manifest.permission.POST_NOTIFICATIONS),
        // The same apps as published outside the Play Store (the builds the kit uses).
        "org.kiwix.kiwixmobile.standalone" to listOf(Manifest.permission.POST_NOTIFICATIONS),
        // The app store (owner 11-30): free, open-source apps, no account. Needs internet, or another phone nearby.
        FDROID to listOf(Manifest.permission.POST_NOTIFICATIONS),
        // Red Cross first aid (owner 12-08), from Google Play: kept and allowed in kiosk; BASTION grants it nothing.
        "com.cube.arc.fa" to emptyList(),
        "com.cube.gdpc.fa" to emptyList(),
    )
    const val FDROID = "org.fdroid.fdroid"
    private val OWN = listOf(
        Manifest.permission.ACCESS_FINE_LOCATION, Manifest.permission.ACCESS_COARSE_LOCATION,
        Manifest.permission.POST_NOTIFICATIONS, "android.permission.ACCESS_LOCAL_NETWORK",
    )

    private fun dpm(c: Context) = c.getSystemService(DevicePolicyManager::class.java)
    private fun admin(c: Context) = ComponentName(c.applicationContext, BastionAdmin::class.java)

    fun isOwner(c: Context): Boolean = runCatching { dpm(c).isDeviceOwnerApp(c.packageName) }.getOrDefault(false)

    @ChecksSdkIntAtLeast(api = Build.VERSION_CODES.UPSIDE_DOWN_CAKE)
    internal fun usesWipeDevice(sdkInt: Int): Boolean = sdkInt >= Build.VERSION_CODES.UPSIDE_DOWN_CAKE

    /** Requests a factory reset without formatting removable storage. The caller handles reset failures. */
    @Suppress("DEPRECATION") // wipeData is required on Android 13 and below.
    internal fun requestFactoryReset(c: Context) {
        val policy = dpm(c)
        if (usesWipeDevice(Build.VERSION.SDK_INT)) policy.wipeDevice(0) else policy.wipeData(0)
    }

    private fun installed(c: Context, pkg: String) = runCatching { c.packageManager.getPackageInfo(pkg, 0) }.isSuccess

    /** Where the PC setup tool puts companion APKs: `Android/media/com.bastion.terminal/kit/`. */
    fun kitFolder(c: Context): File {
        val base = c.externalMediaDirs.firstOrNull { it != null } ?: c.getExternalFilesDir(null) ?: c.filesDir
        return File(base, "kit").apply { mkdirs() }
    }

    /**
     * Enables Location, grants permissions to BASTION and every installed companion, and makes
     * BASTION the home screen. Returns plain-words lines of what was done.
     */
    fun apply(c: Context): List<String> {
        if (!isOwner(c)) return listOf("BASTION is not this phone's device manager, so nothing was changed.")
        val d = dpm(c)
        val a = admin(c)
        val out = ArrayList<String>()
        fun grant(pkg: String, perms: List<String>): Int = perms.count { p ->
            runCatching {
                d.setPermissionGrantState(a, pkg, p, DevicePolicyManager.PERMISSION_GRANT_STATE_GRANTED)
            }.getOrDefault(false)
        }
        out += "BASTION: ${grant(c.packageName, OWN)} permission(s) granted."
        out += if (Build.VERSION.SDK_INT >= 30) {
            runCatching {
                d.setLocationEnabled(a, true)
                if (c.getSystemService(LocationManager::class.java)?.isLocationEnabled == true) "Location is on."
                else "Could not turn on Location. Open Android Location settings to turn it on."
            }.getOrElse { "Could not turn on Location (${it.javaClass.simpleName}). Open Android Location settings to turn it on." }
        } else {
            "Automatic Location setup requires Android 11 or later. To turn it on, open Android Location settings."
        }
        for ((pkg, perms) in COMPANIONS) {
            out += if (installed(c, pkg)) "$pkg: ${grant(pkg, perms)} permission(s) granted." else "$pkg: not installed."
        }
        runCatching {
            val home = IntentFilter(Intent.ACTION_MAIN).apply {
                addCategory(Intent.CATEGORY_HOME); addCategory(Intent.CATEGORY_DEFAULT)
            }
val alias = ComponentName(c.packageName, c.packageName + ".HomeAlias")
            c.packageManager.setComponentEnabledSetting(
                alias, PackageManager.COMPONENT_ENABLED_STATE_ENABLED, PackageManager.DONT_KILL_APP,
            )
            d.addPersistentPreferredActivity(a, home, alias)
            out += "BASTION is the home screen."
        }.onFailure { out += "Could not set the home screen: ${it.message}" }
        refreshKiosk(c)
        Log.i(TAG, out.joinToString(" | "))
        return out
    }

    /**
     * The file picker and Android's install confirmation stay reachable for imports and F-Droid.
     */
    private val EXTRA_KIOSK = listOf(
        "com.google.android.documentsui", "com.android.documentsui",
        "com.google.android.packageinstaller", "com.android.packageinstaller",
    )

    /**
     * The apps kiosk mode allows: BASTION, its companions, the file picker, the install screen, the phone's
     * call and text apps, and the apps the user added ([addedApps]).
     */
    fun refreshKiosk(c: Context) {
        if (!isOwner(c)) return
        restorePhoneApps(c)
        runCatching {
            val packages = listOf(c.packageName) + COMPANIONS.keys + EXTRA_KIOSK + phoneApps(c) + addedApps(c)
            dpm(c).setLockTaskPackages(admin(c), (packages - KioskPolicy.SETTINGS_PACKAGE).toTypedArray())
        }
        runCatching { dpm(c).setLockTaskFeatures(admin(c), KIOSK_FEATURES) }
    }

    /**
     * Ends kiosk lock task for every task, not only this activity's. Android lets only the activity that started lock
     * task stop it ("Invalid uid" from any other); tasks opened while locked (Home, Phone, a companion app) join it and
     * keep the phone locked. The documented exit for the device owner is to revoke the allowlist with
     * setLockTaskPackages, which ends every locked task (developer.android.com/work/dpc/dedicated-devices/lock-task-mode).
     * Found on the emulator 12-11: switching kiosk off from Home left Settings blocked until a restart.
     * The revoke is only the fallback: Android clears the activities of every task that loses the allowlist
     * (LockTaskController.updateLockTaskPackages), so the screens open under kiosk close and BASTION shows Home
     * (release build, emulator 12-11). stopLockTask from the task that started kiosk closes nothing, so it runs first.
     */
    fun endLockTask(activity: android.app.Activity) {
        val am = activity.getSystemService(android.app.ActivityManager::class.java)
        // Only BASTION's kiosk (LOCKED). Screen pinning that the user started (PINNED) is theirs to end.
        if (am.lockTaskModeState != android.app.ActivityManager.LOCK_TASK_MODE_LOCKED) return
        runCatching { activity.stopLockTask() }
        if (am.lockTaskModeState == android.app.ActivityManager.LOCK_TASK_MODE_LOCKED && isOwner(activity)) {
            dpm(activity).setLockTaskPackages(admin(activity), emptyArray())
            refreshKiosk(activity)
        }
    }

    internal fun applyKioskRestrictions(c: Context, enabled: Boolean) {
        if (!isOwner(c)) return
        val d = dpm(c)
        val a = admin(c)
        val wanted = KioskPolicy.restrictions(enabled, BuildConfig.DEBUG)
        // Setting and clearing are idempotent. The per-user query omits global policies on newer Android.
        for (restriction in KioskPolicy.restrictions(enabled = true, debug = false)) {
            if (restriction in wanted) d.addUserRestriction(a, restriction) else d.clearUserRestriction(a, restriction)
        }
    }

    /**
     * What stays usable in kiosk mode. Android's default is the power menu only: no Home or Recent button, so a
     * companion app (ATAK, full screen) could be left only with Back (S24+ 12-02: "stuck in TAK, no home button").
     * A kiosk of several apps keeps Home (BASTION is the home screen and allowed) and Recent to switch between them,
     * the status bar's system info, and notifications, so a team alert or mesh message is seen from inside a companion
     * app (Quick Settings stays off in kiosk mode).
     */
    const val KIOSK_FEATURES =
        DevicePolicyManager.LOCK_TASK_FEATURE_HOME or DevicePolicyManager.LOCK_TASK_FEATURE_OVERVIEW or
            DevicePolicyManager.LOCK_TASK_FEATURE_NOTIFICATIONS or DevicePolicyManager.LOCK_TASK_FEATURE_SYSTEM_INFO or
            DevicePolicyManager.LOCK_TASK_FEATURE_GLOBAL_ACTIONS

    /**
     * The phone's own call, text and contacts apps. A BASTION phone is still a phone: these are never hidden and kiosk
     * mode allows them (S24+ 11-30: "Hide other apps" had hidden the dialer and both messaging apps, so normal calls
     * and texts stopped working). Found by what handles dialling and texting, plus the common package names, because
     * an app that is already hidden no longer answers those queries.
     */
    fun phoneApps(c: Context): Set<String> {
        val pm = c.packageManager
        val found = HashSet(KNOWN_PHONE_APPS)
        listOf(
            Intent(Intent.ACTION_DIAL),
            Intent(Intent.ACTION_SENDTO, Uri.parse("smsto:")),
            Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_APP_MESSAGING),
            Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_APP_CONTACTS),
        ).forEach { i -> runCatching { pm.queryIntentActivities(i, 0).mapTo(found) { it.activityInfo.packageName } } }
        runCatching { c.getSystemService(TelecomManager::class.java)?.defaultDialerPackage }.getOrNull()?.let(found::add)
        runCatching { Telephony.Sms.getDefaultSmsPackage(c) }.getOrNull()?.let(found::add)
        return found
    }

    /**
     * Brings back any call, text or contacts app that is hidden (runs at every start through [refreshKiosk]). Asks
     * Android, not BASTION's own record: the wipe PIN erases that record, and an older BASTION hid these apps.
     */
    fun restorePhoneApps(c: Context): Int {
        if (!isOwner(c)) return 0
        val hidden = HashSet(hiddenApps(c))
        val back = phoneApps(c).count { pkg ->
            runCatching {
                dpm(c).isApplicationHidden(admin(c), pkg) && dpm(c).setApplicationHidden(admin(c), pkg, false)
            }.getOrDefault(false).also { if (it) hidden -= pkg }
        }
        if (back > 0) {
            hiddenPrefs(c).edit().putStringSet("hidden", hidden).apply()
            Log.i(TAG, "brought back $back phone app(s)")
        }
        return back
    }

    internal val KNOWN_PHONE_APPS = setOf(
        "com.samsung.android.dialer", "com.google.android.dialer", "com.android.dialer",
        "com.samsung.android.messaging", "com.google.android.apps.messaging", "com.android.messaging",
        "com.samsung.android.app.contacts", "com.google.android.contacts", "com.android.contacts",
        "com.android.phone", "com.android.server.telecom", "com.samsung.android.incallui",
    )

    /** Installs pinned .apk files from the kit folder silently. Needs the device-manager role. */
    fun installKit(c: Context): List<String> {
        if (!isOwner(c)) return listOf("BASTION is not this phone's device manager, so it cannot install apps by itself.")
        val apks = kitFolder(c).listFiles { f -> f.isFile && f.name.endsWith(".apk", true) }?.sortedBy { it.name }.orEmpty()
        if (apks.isEmpty()) return listOf("No .apk files in ${kitFolder(c).absolutePath}.")
        val pins = runCatching {
            c.assets.open("kit-manifest.json").bufferedReader().use { KitApkPins.parse(it.readText()) }
        }.getOrElse { return listOf("Could not read the bundled kit APK pins. No installs started.") }
        return apks.map { f ->
            runCatching { installPinned(c, f, pins); "${f.name}: install started." }
                .getOrElse { "${f.name}: failed — ${it.message ?: it.javaClass.simpleName}" }
        }
    }

    private fun installPinned(c: Context, source: File, pins: KitApkPins) {
        // Verify and install the same private bytes. The external kit may change during installation.
        val staged = File.createTempFile("kit-", ".apk", c.cacheDir)
        try {
            val digest = MessageDigest.getInstance("SHA-256")
            DigestInputStream(source.inputStream(), digest).use { input ->
                staged.outputStream().use { output -> input.copyTo(output) }
            }
            val pin = pins.find(digest.digest().hex()) ?: error("APK file does not match the bundled kit manifest")
            @Suppress("DEPRECATION") // This overload is required on Android 10–12.
            val info = c.packageManager.getPackageArchiveInfo(staged.path, PackageManager.GET_SIGNING_CERTIFICATES)
                ?: error("Android could not read the APK")
            val currentSigners = info.signingInfo?.apkContentsSigners.orEmpty().map { KitApkPins.sha256(it.toByteArray()) }
            check(pin.matches(info.packageName, currentSigners)) { "APK package or signing certificate does not match its kit pin" }
            install(c, staged, source.name, pin.packageName)
        } finally {
            staged.delete()
        }
    }

    private fun install(c: Context, apk: File, filename: String, pkg: String) {
        val installer = c.packageManager.packageInstaller
        val params = PackageInstaller.SessionParams(PackageInstaller.SessionParams.MODE_FULL_INSTALL)
        params.setAppPackageName(pkg)
        if (Build.VERSION.SDK_INT >= 31) params.setRequireUserAction(PackageInstaller.SessionParams.USER_ACTION_NOT_REQUIRED)
        val id = installer.createSession(params)
        try {
            installer.openSession(id).use { s ->
                apk.inputStream().use { input ->
                    s.openWrite("base.apk", 0, apk.length()).use { out -> input.copyTo(out); s.fsync(out) }
                }
                val done = PendingIntent.getBroadcast(
                    c, id, Intent(c, InstallResult::class.java).putExtra("file", filename),
                    PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_MUTABLE,
                )
                s.commit(done.intentSender)
            }
        } catch (e: Exception) {
            runCatching { installer.abandonSession(id) }
            throw e
        }
    }

    /**
     * Apps that keep their icon when "Hide other apps" is on, besides BASTION and
     * its companions: things the phone can't be operated without.
     */
    private val ESSENTIAL = setOf(
        "com.android.settings", "com.android.documentsui", "com.google.android.documentsui",
        "com.android.bluetooth", "com.google.android.permissioncontroller", "com.android.permissioncontroller",
    )

    private fun hiddenPrefs(c: Context) = c.getSharedPreferences("device", Context.MODE_PRIVATE)

    /** Packages BASTION has hidden (so exactly those can be brought back). */
    fun hiddenApps(c: Context): Set<String> = hiddenPrefs(c).getStringSet("hidden", emptySet()).orEmpty()

    /**
     * Hides every app that has a launcher icon and is not BASTION, a
     * companion or an essential — browser, store, mail, video and so on. A
     * hidden app cannot run or update and uses no battery. Built-in apps are
     * hidden, not deleted (Android keeps them in a read-only area), which on
     * a dedicated device comes to the same thing. System parts without an
     * icon (keyboard, Bluetooth, the launcher that draws the recent-apps
     * screen) are never touched, and neither are the phone's call, text and contacts apps ([phoneApps]) or the apps
     * the user added ([addedApps]); phone apps an older version hid are brought back. Also blocks adding accounts.
     */
    fun hideOtherApps(c: Context): String {
        if (!isOwner(c)) return "BASTION is not this phone's device manager, so it cannot hide apps."
        val phone = phoneApps(c)
        val keep = ESSENTIAL + COMPANIONS.keys + c.packageName + phone + addedApps(c)
        val launcher = Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER)
        val withIcons = c.packageManager.queryIntentActivities(launcher, 0).map { it.activityInfo.packageName }.toSet()
        restorePhoneApps(c)
        val hidden = HashSet(hiddenApps(c))
        var count = 0
        for (pkg in withIcons - keep) {
            if (runCatching { dpm(c).setApplicationHidden(admin(c), pkg, true) }.getOrDefault(false)) {
                hidden += pkg; count++
            }
        }
        hiddenPrefs(c).edit().putStringSet("hidden", hidden).apply()
        runCatching { dpm(c).addUserRestriction(admin(c), android.os.UserManager.DISALLOW_MODIFY_ACCOUNTS) }
        refreshKiosk(c)
        Log.i(TAG, "hid $count app(s)")
        return "Hid $count app(s). ${hidden.size} hidden in total; Phone, Messages and apps you added stay. Adding accounts is blocked."
    }

    /**
     * Apps the user added (owner 11-30: Phone and Messages are the defaults, "we should be able to add additional").
     * An added app is never hidden and kiosk mode allows it. The defaults (BASTION, companions, phone apps) are not in
     * this list and cannot be removed. Kept in its own prefs file, which the wipe PIN erases like the rest.
     */
    fun addedApps(c: Context): Set<String> = addedPrefs(c).getStringSet("added", emptySet()).orEmpty()
    private fun addedPrefs(c: Context) = c.getSharedPreferences("added_apps", Context.MODE_PRIVATE)

    /**
     * Apps the user may add: every app with a launcher icon that isn't already kept, including apps "Hide other apps"
     * hid. Hidden apps are found from Android's own state ([DevicePolicyManager.isApplicationHidden]), not only from
     * BASTION's record, which the wipe PIN erases.
     */
    fun addableApps(c: Context): List<Pair<String, String>> {
        val pm = c.packageManager
        val launcher = Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER)
        val all = runCatching {
            pm.queryIntentActivities(launcher, PackageManager.MATCH_UNINSTALLED_PACKAGES).map { it.activityInfo.packageName }
        }.getOrDefault(emptyList()).toSet()
        val usable = all.filter { pkg ->
            runCatching { pm.getApplicationInfo(pkg, 0) }.isSuccess ||
                (isOwner(c) && runCatching { dpm(c).isApplicationHidden(admin(c), pkg) }.getOrDefault(false))
        }
        val kept = ESSENTIAL + COMPANIONS.keys + c.packageName + phoneApps(c) + addedApps(c)
        return (usable + hiddenApps(c)).toSet().minus(kept).map { appLabel(c, it) to it }.sortedBy { it.first.lowercase() }
    }

    /** The app's name as Android shows it, or the package name if Android can't say (e.g. it was uninstalled). */
    fun appLabel(c: Context, pkg: String): String = runCatching {
        val pm = c.packageManager
        pm.getApplicationLabel(pm.getApplicationInfo(pkg, PackageManager.MATCH_UNINSTALLED_PACKAGES)).toString()
    }.getOrDefault(pkg)

    /** Adds an app: brings it back if BASTION hid it, keeps it from being hidden, and allows it in kiosk mode. */
    fun addApp(c: Context, pkg: String): String {
        addedPrefs(c).edit().putStringSet("added", HashSet(addedApps(c)).apply { add(pkg) }).apply()
        if (isOwner(c) && runCatching { dpm(c).isApplicationHidden(admin(c), pkg) }.getOrDefault(false)) {
            runCatching { dpm(c).setApplicationHidden(admin(c), pkg, false) }
        }
        hiddenPrefs(c).edit().putStringSet("hidden", HashSet(hiddenApps(c)).apply { remove(pkg) }).apply()
        refreshKiosk(c)
        return "Added ${appLabel(c, pkg)}."
    }

    /** Removes an added app from the list. It is hidden again the next time "Hide other apps" is switched on. */
    fun removeApp(c: Context, pkg: String): String {
        addedPrefs(c).edit().putStringSet("added", HashSet(addedApps(c)).apply { remove(pkg) }).apply()
        refreshKiosk(c)
        return "Removed ${appLabel(c, pkg)}."
    }

    /** Brings back every app BASTION hid and allows accounts again. */
    fun showHiddenApps(c: Context): String {
        if (!isOwner(c)) return "BASTION is not this phone's device manager."
        val hidden = hiddenApps(c)
        val restored = hidden.count { pkg ->
            runCatching { dpm(c).setApplicationHidden(admin(c), pkg, false) }.isSuccess
        }
        hiddenPrefs(c).edit().remove("hidden").apply()
        runCatching { dpm(c).clearUserRestriction(admin(c), android.os.UserManager.DISALLOW_MODIFY_ACCOUNTS) }
        return "Brought back $restored app(s)."
    }

    /** Gives the role back, so the phone can be used normally again without a factory reset. */
    fun release(c: Context): String = if (!isOwner(c)) "BASTION is not the device manager." else runCatching {
        // Never leave apps hidden with nothing able to bring them back.
        showHiddenApps(c)
        applyKioskRestrictions(c, enabled = false)
        dpm(c).clearPackagePersistentPreferredActivities(admin(c), c.packageName)
        c.packageManager.setComponentEnabledSetting(
            ComponentName(c.packageName, c.packageName + ".HomeAlias"),
            PackageManager.COMPONENT_ENABLED_STATE_DISABLED, PackageManager.DONT_KILL_APP,
        )
        @Suppress("DEPRECATION")
        dpm(c).clearDeviceOwnerApp(c.packageName)
        "BASTION is no longer the device manager. The phone behaves like an ordinary phone again."
    }.getOrElse { "Could not release: ${it.message}" }
}

/** Logs how each silent install ended. */
class InstallResult : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        val status = intent.getIntExtra(PackageInstaller.EXTRA_STATUS, PackageInstaller.STATUS_FAILURE)
        val msg = intent.getStringExtra(PackageInstaller.EXTRA_STATUS_MESSAGE).orEmpty()
        Log.i("BastionDevice", "install ${intent.getStringExtra("file")}: " +
            (if (status == PackageInstaller.STATUS_SUCCESS) "ok" else "failed ($status) $msg"))
    }
}
