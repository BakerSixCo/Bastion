package com.bastion.terminal.ui

import android.content.ActivityNotFoundException
import android.content.Context
import android.content.Intent
import android.graphics.drawable.Drawable
import android.provider.Telephony
import androidx.activity.compose.BackHandler
import androidx.compose.foundation.ExperimentalFoundationApi
import androidx.compose.foundation.Image
import androidx.compose.foundation.clickable
import androidx.compose.foundation.combinedClickable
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
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Add
import androidx.compose.material.icons.filled.Close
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
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.hapticfeedback.HapticFeedbackType
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.LocalHapticFeedback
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

/**
 * The Red Cross first-aid app (owner 2026-12-08, "Yes"): official first aid, and its content is preloaded, so it works
 * with no signal (its Google Play listing). The American Red Cross edition first, IFRC's as the alternative. Google Play
 * only, with no official direct download, so the kit cannot carry it, and it needs a Google account. The owner's phones
 * have none (12-08: "I'm not logging into Google"), so there it never shows. Unofficial copies and Aurora Store's shared
 * anonymous accounts are not offered: they are not a trusted or reliable source.
 */
internal val RED_CROSS_FIRST_AID = listOf("com.cube.arc.fa", "com.cube.gdpc.fa")

/** Kit companion apps, shown on Home when installed (the same app outside the Play Store has its own package). */
internal val COMPANION_APPS = listOf(
    listOf("com.geeksville.mesh"),
    listOf("com.atakmap.app.civ"),
    RED_CROSS_FIRST_AID,
    listOf("org.kiwix.kiwixmobile.standalone", "org.kiwix.kiwixmobile"),
    listOf(DeviceManager.FDROID),
)

/**
 * Home's apps, in launcher order: Phone and Messages (the phone's own; owner 11-30 "those two should be default"),
 * the installed companions (Meshtastic, ATAK, Red Cross First Aid, Kiwix, F-Droid), then the apps the user added. Android's own
 * settings are not here: they are "Phone settings" in BASTION Settings (owner 12-01: two things called Settings).
 */
internal fun homeApps(c: Context): List<AppTile> {
    val pm = c.packageManager
    val tiles = ArrayList<AppTile>()
    tiles += AppTile("phone", "Phone", Intent(Intent.ACTION_DIAL), false, Icons.Filled.Phone)
    tiles += AppTile("messages", "Messages", messagesIntent(c), false, BastionIcons.Sms)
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

/**
 * The phone's own texting app, opened the way a launcher opens it, so the tile also shows that app's icon. It is the
 * app holding Android's SMS role, else the only messaging app. The category selector used before opens Android's
 * chooser when two apps can text (S24+ 12-05: Google and Samsung Messages), and kiosk mode blocks that chooser, so the
 * tile did nothing and showed BASTION's icon. The selector stays only when no single app can be named.
 */
internal fun messagesIntent(c: Context): Intent {
    val pm = c.packageManager
    val handlers = runCatching {
        pm.queryIntentActivities(Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_APP_MESSAGING), 0)
            .map { it.activityInfo.packageName }
    }.getOrDefault(emptyList())
    val default = runCatching { Telephony.Sms.getDefaultSmsPackage(c) }.getOrNull()
    return messagesPackage(default, handlers)?.let { pm.getLaunchIntentForPackage(it) }
        ?: Intent.makeMainSelectorActivity(Intent.ACTION_MAIN, Intent.CATEGORY_APP_MESSAGING)
}

/** Which app the Messages tile opens: the SMS role holder, else the only messaging app; null lets Android choose. */
internal fun messagesPackage(defaultSms: String?, handlers: List<String>): String? =
    defaultSms?.takeIf { it.isNotBlank() } ?: handlers.distinct().singleOrNull()

/** Where the Apps grid reads and changes its apps: the phone's, or a test's (AppsGridUiTest). */
internal class AppsSource(
    val list: (Context) -> List<AppTile> = ::homeApps,
    val remove: (Context, String) -> String = DeviceManager::removeApp,
    val add: (Context, String) -> String = DeviceManager::addApp,
)

private fun iconOf(c: Context, tile: AppTile): Drawable? = runCatching {
    val pm = c.packageManager
    if (tile.removable || tile.fallback == null) pm.getApplicationIcon(tile.key)
    // No default app set: Android resolves to its chooser ("android"); show BASTION's own icon instead.
    else pm.resolveActivity(tile.intent, 0)?.takeIf { it.activityInfo.packageName != "android" }?.loadIcon(pm)
}.getOrNull()

private fun Drawable.image(): ImageBitmap = toBitmap(144, 144).asImageBitmap()

/**
 * The Apps grid on Home, like a launcher's: each app's own icon and name, one large target per app, "Add app" last.
 * Removing is only in edit mode: "Edit" in the header, or a long press on a tile (the launcher gesture; the button is
 * its visible alternative). A stray tap never removes an app; Back or "Done" leaves edit mode.
 */
@OptIn(ExperimentalFoundationApi::class)
@Composable
internal fun AppsGrid(
    onMessage: (String) -> Unit,
    onUndoable: (String, () -> Unit) -> Unit = { m, _ -> onMessage(m) },
    source: AppsSource = remember { AppsSource() },
) {
    val ctx = LocalContext.current
    val haptics = LocalHapticFeedback.current
    var tick by remember { mutableIntStateOf(0) }
    var editing by rememberSaveable { mutableStateOf(false) }
    var picking by rememberSaveable { mutableStateOf(false) }
    var tiles by remember { mutableStateOf<List<AppTile>?>(null) }   // null: not read yet
    var icons by remember { mutableStateOf<Map<String, ImageBitmap>>(emptyMap()) }
    LaunchedEffect(tick) {
        val t = withContext(Dispatchers.IO) { source.list(ctx) }
        tiles = t
        if (t.none { it.removable }) editing = false   // nothing left to remove
        icons = withContext(Dispatchers.IO) { t.mapNotNull { tile -> iconOf(ctx, tile)?.let { tile.key to it.image() } }.toMap() }
    }
    val shown = tiles
    val canEdit = shown.orEmpty().any { it.removable }
    BackHandler(enabled = editing) { editing = false }

    Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
        Row(Modifier.heightIn(min = 48.dp), verticalAlignment = Alignment.CenterVertically) {
            Text("Apps", style = MaterialTheme.typography.titleMedium, modifier = Modifier.weight(1f).semantics { heading() })
            if (canEdit || editing) {
                TextButton(onClick = { editing = !editing }, modifier = Modifier.heightIn(min = 48.dp)) {
                    Text(if (editing) "Done" else "Edit")
                }
            }
        }
        if (editing) {
            Text(
                "Tap × to take an app off Home. Phone, Messages and the kit apps stay.",
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
        BoxWithConstraints(Modifier.fillMaxWidth()) {
            if (shown == null) {
                // One row high while the apps are read, so the cards below do not jump when the tiles appear.
                Spacer(Modifier.heightIn(min = 88.dp))
                return@BoxWithConstraints
            }
            val columns = HomeText.appColumns(maxWidth.value, LocalDensity.current.fontScale)
            val cells: List<AppTile?> = shown + if (editing) emptyList() else listOf(null)   // null = "Add app"
            Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
                cells.chunked(columns).forEach { row ->
                    Row(Modifier.fillMaxWidth()) {
                        row.forEach { tile ->
                            Box(Modifier.weight(1f)) {
                                if (tile == null) {
                                    Tile("Add app", null, Icons.Filled.Add) { picking = true }
                                } else {
                                    Tile(
                                        tile.label, icons[tile.key], tile.fallback,
                                        enabled = !editing,
                                        onLongClick = if (canEdit) {
                                            { haptics.performHapticFeedback(HapticFeedbackType.LongPress); editing = true }
                                        } else null,
                                        onClick = {
                                            if (editing) return@Tile
                                            try {
                                                ctx.startActivity(Intent(tile.intent).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
                                            } catch (_: ActivityNotFoundException) {
                                                onMessage("${tile.label} is not available on this phone.")
                                            } catch (_: SecurityException) {
                                                onMessage("${tile.label} is not available on this phone.")
                                            }
                                        },
                                    )
                                    if (editing && tile.removable) {
                                        // A small badge on the icon's corner, with a full 48 dp touch target around it.
                                        IconButton(
                                            onClick = {
                                                // Undo in the snackbar (Material: an action that takes something away offers Undo).
                                                val pkg = tile.key
                                                onUndoable(source.remove(ctx, pkg)) { source.add(ctx, pkg); tick++ }
                                                tick++
                                            },
                                            modifier = Modifier.align(Alignment.TopEnd).size(48.dp),
                                        ) {
                                            Surface(shape = CircleShape, color = MaterialTheme.colorScheme.error, modifier = Modifier.size(28.dp)) {
                                                Icon(Icons.Filled.Close, contentDescription = "Remove ${tile.label} from Home",
                                                    tint = MaterialTheme.colorScheme.onError, modifier = Modifier.padding(4.dp))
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

@OptIn(ExperimentalFoundationApi::class)
@Composable
private fun Tile(
    label: String,
    image: ImageBitmap?,
    fallback: ImageVector?,
    enabled: Boolean = true,
    onLongClick: (() -> Unit)? = null,
    onClick: () -> Unit,
) {
    Column(
        Modifier
            .fillMaxWidth()
            .heightIn(min = 88.dp)
            .clip(MaterialTheme.shapes.medium)
            .combinedClickable(
                enabled = enabled,
                role = Role.Button,
                onLongClickLabel = if (onLongClick != null) "edit the apps on Home" else null,
                onLongClick = onLongClick,
                onClick = onClick,
            )
            .padding(vertical = 8.dp, horizontal = 4.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.spacedBy(4.dp),
    ) {
        when {
            image != null -> Image(image, contentDescription = null, modifier = Modifier.size(48.dp))
            fallback != null -> Surface(shape = CircleShape, color = MaterialTheme.colorScheme.secondaryContainer) {
                Icon(fallback, contentDescription = null, modifier = Modifier.padding(12.dp).size(24.dp),
                    tint = MaterialTheme.colorScheme.onSecondaryContainer)
            }
            else -> Spacer(Modifier.size(48.dp))
        }
        // Two lines, so a long name ("Meshtastic") is not cut at large font sizes.
        Text(label, style = MaterialTheme.typography.labelLarge, maxLines = 2, overflow = TextOverflow.Ellipsis, textAlign = TextAlign.Center)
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
            val list = choices
            when {
                list == null -> Text("Looking for apps…")
                list.isEmpty() -> Text("Every installed app is already on Home. Install more with F-Droid.")
                // A lazy list: a phone can have a hundred apps or more.
                else -> LazyColumn {
                    items(list, key = { it.second }) { (label, pkg) ->
                        Row(
                            Modifier
                                .fillMaxWidth()
                                .heightIn(min = 56.dp)
                                .clickable(role = Role.Button, onClickLabel = "add to Home") { onAdded(DeviceManager.addApp(ctx, pkg)) }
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
