package com.bastion.terminal.ui

import android.content.ActivityNotFoundException
import android.content.Context
import android.content.Intent
import android.graphics.drawable.Drawable
import androidx.compose.foundation.Image
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Add
import androidx.compose.material.icons.filled.Close
import androidx.compose.material.icons.filled.Email
import androidx.compose.material.icons.filled.Phone
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.core.graphics.drawable.toBitmap
import com.bastion.terminal.device.DeviceManager
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

/** One app on Home. [removable]: added by the user (the defaults and kit companions cannot be removed here). */
internal data class AppTile(val key: String, val label: String, val intent: Intent, val removable: Boolean, val fallback: ImageVector?)

/** Kit companion apps, shown on Home when installed (the same app outside the Play Store has its own package). */
internal val COMPANION_APPS = listOf(
    listOf("com.geeksville.mesh"),
    listOf("com.atakmap.app.civ"),
    listOf("org.kiwix.kiwixmobile.standalone", "org.kiwix.kiwixmobile"),
    listOf(DeviceManager.FDROID),
)

/**
 * Home's apps, in launcher order: Phone and Messages (the phone's own; owner 11-30 "those two should be default"),
 * the installed kit companions (Meshtastic, ATAK, Kiwix, F-Droid), then the apps the user added. Android's own
 * settings are not here: they are "Phone settings" in BASTION Settings (owner 12-01: two things called Settings).
 */
internal fun homeApps(c: Context): List<AppTile> {
    val pm = c.packageManager
    val tiles = ArrayList<AppTile>()
    tiles += AppTile("phone", "Phone", Intent(Intent.ACTION_DIAL), false, Icons.Filled.Phone)
    tiles += AppTile(
        "messages", "Messages",
        Intent.makeMainSelectorActivity(Intent.ACTION_MAIN, Intent.CATEGORY_APP_MESSAGING), false, Icons.Filled.Email,
    )
    for (choices in COMPANION_APPS) {
        val pkg = choices.firstOrNull { pm.getLaunchIntentForPackage(it) != null } ?: continue
        tiles += AppTile(pkg, DeviceManager.appLabel(c, pkg), pm.getLaunchIntentForPackage(pkg)!!, false, null)
    }
    val shown = tiles.map { it.key }.toSet()
    DeviceManager.addedApps(c).filter { it !in shown }.mapNotNull { pkg ->
        pm.getLaunchIntentForPackage(pkg)?.let { AppTile(pkg, DeviceManager.appLabel(c, pkg), it, true, null) }
    }.sortedBy { it.label.lowercase() }.forEach { tiles += it }
    return tiles
}

private fun iconOf(c: Context, tile: AppTile): Drawable? = runCatching {
    val pm = c.packageManager
    if (tile.removable || tile.fallback == null) pm.getApplicationIcon(tile.key)
    // No default app set: Android resolves to its chooser ("android"); show BASTION's own icon instead.
    else pm.resolveActivity(tile.intent, 0)?.takeIf { it.activityInfo.packageName != "android" }?.loadIcon(pm)
}.getOrNull()

private fun Drawable.image(): ImageBitmap = toBitmap(144, 144).asImageBitmap()

/**
 * The Apps grid on Home: each app's own icon and name, the same 48 dp+ target for all, and "Add app" last. Removing
 * is only in edit mode ("Edit" in the header, a visible alternative to long-press), so a stray tap never removes one.
 */
@Composable
internal fun AppsGrid(onMessage: (String) -> Unit) {
    val ctx = LocalContext.current
    var tick by remember { mutableIntStateOf(0) }
    var editing by rememberSaveable { mutableStateOf(false) }
    var picking by rememberSaveable { mutableStateOf(false) }
    var tiles by remember { mutableStateOf<List<AppTile>>(emptyList()) }
    var icons by remember { mutableStateOf<Map<String, ImageBitmap>>(emptyMap()) }
    LaunchedEffect(tick) {
        val t = withContext(Dispatchers.IO) { homeApps(ctx) }
        tiles = t
        icons = withContext(Dispatchers.IO) { t.mapNotNull { tile -> iconOf(ctx, tile)?.let { tile.key to it.image() } }.toMap() }
    }

    Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Text("Apps", style = MaterialTheme.typography.titleMedium, modifier = Modifier.weight(1f).semantics { heading() })
            if (tiles.any { it.removable } || editing) {
                TextButton(onClick = { editing = !editing }, modifier = Modifier.heightIn(min = 48.dp)) {
                    Text(if (editing) "Done" else "Edit")
                }
            }
        }
        BoxWithConstraints(Modifier.fillMaxWidth()) {
            val columns = (maxWidth / 88.dp).toInt().coerceIn(4, 8)
            val cells: List<AppTile?> = tiles + if (editing) emptyList() else listOf(null)   // null = "Add app"
            Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
                cells.chunked(columns).forEach { row ->
                    Row(Modifier.fillMaxWidth()) {
                        row.forEach { tile ->
                            Box(Modifier.weight(1f)) {
                                if (tile == null) {
                                    Tile("Add app", null, Icons.Filled.Add) { picking = true }
                                } else {
                                    Tile(tile.label, icons[tile.key], tile.fallback, onClick = {
                                        if (editing) return@Tile
                                        try {
                                            ctx.startActivity(Intent(tile.intent).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
                                        } catch (_: ActivityNotFoundException) {
                                            onMessage("${tile.label} is not available on this phone.")
                                        } catch (_: SecurityException) {
                                            onMessage("${tile.label} is not available on this phone.")
                                        }
                                    })
                                    if (editing && tile.removable) {
                                        Surface(
                                            shape = MaterialTheme.shapes.extraLarge,
                                            color = MaterialTheme.colorScheme.errorContainer,
                                            modifier = Modifier.align(Alignment.TopEnd),
                                        ) {
                                            IconButton(onClick = { onMessage(DeviceManager.removeApp(ctx, tile.key)); tick++ }) {
                                                Icon(Icons.Filled.Close, contentDescription = "Remove ${tile.label} from Home",
                                                    tint = MaterialTheme.colorScheme.onErrorContainer)
                                            }
                                        }
                                    }
                                }
                            }
                        }
                        repeat(columns - row.size) { Spacer(Modifier.weight(1f)) }
                    }
                }
            }
        }
    }
    if (picking) AddAppDialog(onDismiss = { picking = false }, onAdded = { onMessage(it); picking = false; tick++ })
}

@Composable
private fun Tile(label: String, image: ImageBitmap?, fallback: ImageVector?, onClick: () -> Unit) {
    Column(
        Modifier
            .fillMaxWidth()
            .heightIn(min = 88.dp)
            .clickable(role = Role.Button, onClick = onClick)
            .padding(vertical = 6.dp, horizontal = 2.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.spacedBy(4.dp),
    ) {
        when {
            image != null -> Image(image, contentDescription = null, modifier = Modifier.size(48.dp))
            fallback != null -> Surface(shape = MaterialTheme.shapes.extraLarge, color = MaterialTheme.colorScheme.secondaryContainer) {
                Icon(fallback, contentDescription = null, modifier = Modifier.padding(12.dp).size(24.dp),
                    tint = MaterialTheme.colorScheme.onSecondaryContainer)
            }
            else -> Spacer(Modifier.size(48.dp))
        }
        Text(label, style = MaterialTheme.typography.labelMedium, maxLines = 1, overflow = TextOverflow.Ellipsis, textAlign = TextAlign.Center)
    }
}

/** Every installed app with an icon that isn't already on Home, including apps "Hide other apps" hid. */
@Composable
private fun AddAppDialog(onDismiss: () -> Unit, onAdded: (String) -> Unit) {
    val ctx = LocalContext.current
    var choices by remember { mutableStateOf<List<Pair<String, String>>?>(null) }
    var icons by remember { mutableStateOf<Map<String, ImageBitmap>>(emptyMap()) }
    LaunchedEffect(Unit) {
        val c = withContext(Dispatchers.IO) { DeviceManager.addableApps(ctx) }
        choices = c
        icons = withContext(Dispatchers.IO) {
            c.mapNotNull { (_, pkg) -> runCatching { ctx.packageManager.getApplicationIcon(pkg).image() }.getOrNull()?.let { pkg to it } }.toMap()
        }
    }
    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text("Add an app to Home") },
        text = {
            Column(Modifier.verticalScroll(rememberScrollState())) {
                val list = choices
                when {
                    list == null -> Text("Looking for apps…")
                    list.isEmpty() -> Text("Every installed app is already on Home. Install more with F-Droid.")
                    else -> list.forEach { (label, pkg) ->
                        Row(
                            Modifier
                                .fillMaxWidth()
                                .heightIn(min = 56.dp)
                                .clickable { onAdded(DeviceManager.addApp(ctx, pkg)) }
                                .padding(horizontal = 4.dp),
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.spacedBy(16.dp),
                        ) {
                            icons[pkg]?.let { Image(it, contentDescription = null, modifier = Modifier.size(40.dp)) }
                                ?: Spacer(Modifier.size(40.dp))
                            Text(label, style = MaterialTheme.typography.bodyLarge)
                        }
                    }
                }
            }
        },
        confirmButton = { TextButton(onClick = onDismiss) { Text("Cancel") } },
    )
}
