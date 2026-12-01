package com.bastion.terminal.ui

import android.content.ActivityNotFoundException
import android.os.StatFs
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import android.content.Intent
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawingPadding
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Card
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.FilterChip
import com.bastion.terminal.ai.ModelBackend
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableLongStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.compose.ui.semantics.heading
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.ui.semantics.semantics
import com.bastion.terminal.ai.AiState
import com.bastion.terminal.device.DeviceManager
import com.bastion.terminal.ai.LocalAi
import com.bastion.terminal.kiwix.ZimLibrary
import com.bastion.terminal.kiwix.ZimState
import com.bastion.terminal.data.LibraryStore
import com.bastion.terminal.hw.DeviceCheckScreen
import kotlinx.coroutines.launch
import com.bastion.terminal.data.TextUtil

/**
 * BASTION's settings, opened from the gear at the top right (`nav-home-1`, owner 11-30): everything that used to be
 * on Home, grouped into sections. Android's own settings are "Phone settings" here (owner 12-01: one name per thing).
 * The device-manager controls ask for the app PIN again when one is set (review 12-01, finding 3).
 */
@OptIn(androidx.compose.material3.ExperimentalMaterial3Api::class)
@Composable
fun SettingsScreen(onClose: () -> Unit) {
    val ctx = LocalContext.current
    val setup = rememberSetupStatus()
    var showGuide by androidx.compose.runtime.saveable.rememberSaveable { mutableStateOf(false) }
    var showPhoneCheck by androidx.compose.runtime.saveable.rememberSaveable { mutableStateOf(false) }
    if (showGuide) {
        androidx.activity.compose.BackHandler { showGuide = false }
        androidx.compose.foundation.layout.Box(Modifier.fillMaxSize().safeDrawingPadding()) { SetupGuide(setup, onClose = { showGuide = false }) }
        return
    }
    if (showPhoneCheck) {
        androidx.activity.compose.BackHandler { showPhoneCheck = false }
        DeviceCheckScreen(Modifier.fillMaxSize().safeDrawingPadding(), onClose = { showPhoneCheck = false })
        return
    }
    androidx.activity.compose.BackHandler(onBack = onClose)
    val store = remember { LibraryStore.get(ctx) }
    val tick by store.changeCounter.collectAsState()
    var docCount by remember { mutableIntStateOf(0) }
    var docBytes by remember { mutableLongStateOf(0L) }
    val bulk by store.bulkStatus.collectAsState()
    LaunchedEffect(tick) {
        val (c, b) = store.stats()
        docCount = c
        docBytes = b
    }

    androidx.compose.material3.Scaffold(
        topBar = {
            androidx.compose.material3.TopAppBar(
                title = { Text("Settings") },
                navigationIcon = {
                    androidx.compose.material3.IconButton(onClick = onClose) {
                        androidx.compose.material3.Icon(
                            androidx.compose.material.icons.Icons.AutoMirrored.Filled.ArrowBack, contentDescription = "Back",
                        )
                    }
                },
            )
        },
    ) { pad ->
        Column(
            Modifier
                .padding(pad)
                .fillMaxSize()
                .verticalScroll(rememberScrollState())
                .padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp),
        ) {
            SetupCard(setup, onOpen = { showGuide = true })

            Section("Library and AI")
            StatusCard(
                title = "Library",
                ok = docCount > 0,
                body = if (docCount > 0) {
                    "$docCount document(s), ${TextUtil.formatSize(docBytes)} indexed. Full-text search works fully offline."
                } else {
                    "No documents yet. Import text, Markdown, PDF or EPUB files in the Library tab."
                } + (if (bulk.isBlank()) "" else "\n$bulk"),
            )
            LocalAiCard()
            ZimCard()

            Section("Security")
            SecurityCard()

            Section("Screen")
            ScreenCard()

            Section("Apps")
            AppsSettingsCard()

            Section("Device manager")
            AdminGate {
                DeviceCard()
                OutlinedButton(onClick = { showPhoneCheck = true }, modifier = Modifier.heightIn(min = 48.dp)) { Text("Phone check") }
            }

            Section("Storage")
            val freeBytes = remember { StatFs(ctx.filesDir.path).availableBytes }
            StatusCard(
                title = "Storage",
                ok = freeBytes > 500_000_000L,
                body = "${TextUtil.formatSize(freeBytes)} free in app storage.",
            )

            Section("About")
            AboutCard()
        }
    }
}

/** A section heading (TalkBack announces it as a heading, so users can jump between sections). */
@Composable
private fun Section(title: String) {
    Text(
        title,
        style = MaterialTheme.typography.titleSmall,
        color = MaterialTheme.colorScheme.primary,
        modifier = Modifier.padding(top = 8.dp).semantics { heading() },
    )
}

/**
 * Shows [content] only after the app PIN is typed again, when one is set (like Android's "confirm your PIN" before
 * security settings). Never wipes ([com.bastion.terminal.security.AppLock.confirm]). Unlocked until Settings closes.
 */
@Composable
private fun AdminGate(content: @Composable () -> Unit) {
    val ctx = LocalContext.current
    var open by remember { mutableStateOf(!com.bastion.terminal.security.AppLock.hasAppPin(ctx)) }
    if (open) {
        content()
        return
    }
    var pin by remember { mutableStateOf("") }
    var note by remember { mutableStateOf<String?>(null) }
    Card {
        Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Text("Enter the app PIN to change how BASTION manages this phone.", style = MaterialTheme.typography.bodyMedium)
            androidx.compose.material3.OutlinedTextField(
                value = pin,
                onValueChange = { v -> pin = v.filter { it.isDigit() }.take(12) },
                label = { Text("App PIN") },
                singleLine = true,
                visualTransformation = androidx.compose.ui.text.input.PasswordVisualTransformation(),
                keyboardOptions = androidx.compose.foundation.text.KeyboardOptions(
                    keyboardType = androidx.compose.ui.text.input.KeyboardType.NumberPassword,
                ),
                modifier = Modifier.fillMaxWidth(),
            )
            OutlinedButton(
                enabled = pin.length >= 4,
                modifier = Modifier.heightIn(min = 48.dp),
                onClick = {
                    note = when (com.bastion.terminal.security.AppLock.confirm(ctx, pin)) {
                        com.bastion.terminal.security.AppLock.Result.OPEN -> { open = true; null }
                        com.bastion.terminal.security.AppLock.Result.LOCKED_OUT ->
                            "Too many wrong tries. Wait ${com.bastion.terminal.security.AppLock.lockedForSeconds()} s."
                        else -> "Wrong PIN."
                    }
                    pin = ""
                },
            ) { Text("Unlock") }
            note?.let { Text(it, color = MaterialTheme.colorScheme.error, style = MaterialTheme.typography.bodySmall) }
        }
    }
}

/** Apps on Home, and Android's own settings ("Phone settings": the phone's settings app, not BASTION's). */
@Composable
private fun AppsSettingsCard() {
    val ctx = LocalContext.current
    var tick by remember { mutableIntStateOf(0) }
    var note by remember { mutableStateOf<String?>(null) }
    val added = remember(tick) {
        DeviceManager.addedApps(ctx).map { DeviceManager.appLabel(ctx, it) to it }.sortedBy { it.first.lowercase() }
    }
    Card {
        Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Text("Kit apps", style = MaterialTheme.typography.titleSmall)
            COMPANION_APPS.forEach { choices ->
                val pkg = choices.firstOrNull { ctx.packageManager.getLaunchIntentForPackage(it) != null }
                val name = pkg?.let { DeviceManager.appLabel(ctx, it) } ?: KIT_NAMES[choices.first()] ?: choices.first()
                Text(
                    name + if (pkg != null) ": on Home" else ": not installed (Device manager, Install kit apps)",
                    style = MaterialTheme.typography.bodyMedium,
                )
            }
            Text("Apps you added", style = MaterialTheme.typography.titleSmall)
            if (added.isEmpty()) Text("None. Use “Add app” on Home.", style = MaterialTheme.typography.bodyMedium)
            added.forEach { (label, pkg) ->
                Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
                    Text(label, Modifier.weight(1f), style = MaterialTheme.typography.bodyLarge)
                    TextButton(onClick = { note = DeviceManager.removeApp(ctx, pkg); tick++ }, modifier = Modifier.heightIn(min = 48.dp)) {
                        Text("Remove")
                    }
                }
            }
            OutlinedButton(
                modifier = Modifier.heightIn(min = 48.dp),
                onClick = {
                    note = try {
                        ctx.startActivity(Intent(android.provider.Settings.ACTION_SETTINGS).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
                        null
                    } catch (_: ActivityNotFoundException) {
                        "This phone has no settings app."
                    } catch (_: SecurityException) {
                        "This phone has no settings app."
                    }
                },
            ) { Text("Phone settings") }
            Text(
                "Android's own settings: Wi-Fi, Bluetooth, display, sound.",
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
            note?.let { Text(it, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant) }
        }
    }
}

private val KIT_NAMES = mapOf(
    "com.geeksville.mesh" to "Meshtastic", "com.atakmap.app.civ" to "ATAK-CIV",
    "org.kiwix.kiwixmobile.standalone" to "Kiwix", DeviceManager.FDROID to "F-Droid",
)

@Composable
private fun AboutCard() {
    val ctx = LocalContext.current
    val info = remember { runCatching { ctx.packageManager.getPackageInfo(ctx.packageName, 0) }.getOrNull() }
    Card {
        Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
            Text("BASTION ${info?.versionName.orEmpty()}", style = MaterialTheme.typography.titleMedium)
            Text("Backcountry AI & Situational Terminal for Information & Off-grid Networking.", style = MaterialTheme.typography.bodyMedium)
            Text(
                "Free software under the GNU General Public License, version 3.",
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
    }
}

@Composable
private fun StatusCard(title: String, ok: Boolean, body: String) {
    Card {
        Column(Modifier.padding(16.dp)) {
            Text(
                (if (ok) "● " else "○ ") + title,
                style = MaterialTheme.typography.titleMedium,
                color = if (ok) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.onSurface,
            )
            Spacer(Modifier.height(4.dp))
            Text(body, style = MaterialTheme.typography.bodyMedium)
        }
    }
}

@Composable
private fun LocalAiCard() {
    val ctx = LocalContext.current
    val ai = remember { LocalAi.get(ctx) }
    val state by ai.state.collectAsState()
    val scope = rememberCoroutineScope()
    var message by remember { mutableStateOf<String?>(null) }
    val picker = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        if (uri != null) scope.launch { message = ai.importModel(uri) }
    }
    val busy = state is AiState.Importing || state is AiState.Loading

    Card {
        Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
            val ok = state is AiState.Ready || state is AiState.Loaded
            Text(
                (if (ok) "● " else "○ ") + "Local AI",
                style = MaterialTheme.typography.titleMedium,
                color = if (ok) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.onSurface,
            )
            Text(localAiBody(state), style = MaterialTheme.typography.bodyMedium)
            (state as? AiState.Importing)?.let { s ->
                val total = s.totalBytes
                if (total != null && total > 0) {
                    LinearProgressIndicator(progress = { s.copiedBytes.toFloat() / total }, modifier = Modifier.fillMaxWidth())
                } else {
                    LinearProgressIndicator(Modifier.fillMaxWidth())
                }
            }
            if (state is AiState.Loading) LinearProgressIndicator(Modifier.fillMaxWidth())
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                OutlinedButton(
                    enabled = !busy,
                    onClick = {
                        message = null
                        try {
                            picker.launch(arrayOf("*/*"))
                        } catch (_: ActivityNotFoundException) {
                            message = "This device has no file picker app, so a model cannot be imported here."
                        }
                    },
                ) { Text(if (state is AiState.NoModel) "Import model file" else "Add another model") }
                if (state is AiState.Loaded) {
                    OutlinedButton(onClick = { scope.launch { ai.unload() } }) { Text("Unload") }
                }
            }
            // Which model to use, when there is more than one.
            val models = remember(state) { ai.models() }
            if (models.size > 1) {
                var chosen by remember(state) { mutableStateOf(ai.chosenName()) }
                Text("Model: " + (ai.currentModelFile()?.nameWithoutExtension ?: "-") + (if (chosen == null) " (chosen for this phone)" else ""),
                    style = MaterialTheme.typography.bodySmall)
                Row(Modifier.horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    FilterChip(selected = chosen == null, enabled = !busy, label = { Text("Choose for me") },
                        onClick = { chosen = null; scope.launch { ai.select(null) } })
                    models.forEach { f ->
                        FilterChip(selected = chosen == f.name, enabled = !busy,
                            label = { Text(f.nameWithoutExtension + " · " + TextUtil.formatSize(f.length())) },
                            onClick = { chosen = f.name; scope.launch { ai.select(f.name) } })
                    }
                }
                ai.currentModelFile()?.takeIf { !ai.fitsMemory(it) }?.let { f ->
                    Text(
                        "${f.nameWithoutExtension} is large for this phone's ${TextUtil.formatSize(ai.phoneMemory())} of memory: it may be slow or be stopped by Android.",
                        style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.error,
                    )
                }
                chosen?.let { name ->
                    TextButton(enabled = !busy, onClick = { scope.launch { ai.remove(name) } }) { Text("Remove ${name.removeSuffix(LocalAi.MODEL_EXT)} from this phone") }
                }
            }
            if (state !is AiState.NoModel) {
                var backend by remember { mutableStateOf(ai.backend()) }
                Text("Compute: " + when (backend) {
                    ModelBackend.AUTO -> "Auto (GPU if available, else CPU)"
                    ModelBackend.GPU -> "GPU only"
                    ModelBackend.CPU -> "CPU only"
                }, style = MaterialTheme.typography.bodySmall)
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    ModelBackend.entries.forEach { b ->
                        FilterChip(
                            selected = backend == b,
                            enabled = !busy,
                            onClick = { backend = b; scope.launch { ai.setBackend(b) } },
                            label = { Text(if (b == ModelBackend.AUTO) "Auto" else b.name) },
                        )
                    }
                }
            }
            message?.let {
                Text(it, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
            Text(
                "Nothing is sent to any cloud service. BASTION's only network connection is to the Meshtastic app on this phone (for units and TAK chat); it never connects to the internet.",
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
    }
}

private fun localAiBody(s: AiState): String = when (s) {
    is AiState.NoModel -> "Not installed. No model file is present, so Ask returns matching library " +
        "passages only. Import a LiteRT-LM model (.litertlm), e.g. Gemma 4 E2B, copied onto this phone."
    is AiState.Importing -> "Importing model… ${TextUtil.formatSize(s.copiedBytes)}" +
        (s.totalBytes?.let { " of ${TextUtil.formatSize(it)}" } ?: "")
    is AiState.Ready -> "Model file present: ${s.file.name} (${TextUtil.formatSize(s.file.length())}). " +
        "Not loaded yet — it loads on the first question in Ask."
    is AiState.Loading -> "Loading ${s.file.name} into memory…"
    is AiState.Loaded -> "Loaded: ${s.label} (load took ${"%.1f".format(java.util.Locale.US, s.loadSeconds)} s). " +
        "Ask can answer from your library with citations." + (s.note?.let { "\n$it" } ?: "")
    is AiState.Failed -> s.reason + (s.file?.let { " File: ${it.name}." } ?: "")
}

@Composable
private fun ZimCard() {
    val ctx = LocalContext.current
    val zim = remember { ZimLibrary.get(ctx) }
    val state by zim.state.collectAsState()
    val scope = rememberCoroutineScope()
    var message by remember { mutableStateOf<String?>(null) }
    var toSd by remember { mutableStateOf(false) }
    val sd = remember(state) { zim.sdFolder() }
    val picker = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        if (uri != null) scope.launch { message = zim.add(uri, toSdCard = toSd) }
    }
    val busy = state is ZimState.Opening || state is ZimState.Copying
    fun pick(sdCard: Boolean) {
        message = null
        toSd = sdCard
        try {
            picker.launch(arrayOf("*/*"))
        } catch (_: ActivityNotFoundException) {
            message = "This device has no file picker app, so a ZIM cannot be added here."
        }
    }

    Card {
        Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
            val ok = state is ZimState.Ready
            Text(
                (if (ok) "● " else "○ ") + "Offline reference (ZIM)",
                style = MaterialTheme.typography.titleMedium,
                color = if (ok) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.onSurface,
            )
            when (val s = state) {
                is ZimState.Ready -> {
                    Text(
                        "Ask searches ${if (s.zims.size == 1) "this file" else "all ${s.zims.size} files"} alongside your library:",
                        style = MaterialTheme.typography.bodyMedium,
                    )
                    s.zims.forEach { z ->
                        Row(verticalAlignment = Alignment.CenterVertically) {
                            Text(
                                "“${z.title}”" + (z.date?.let { " ($it)" } ?: "") +
                                    " — ${"%,d".format(z.articleCount)} articles, ${TextUtil.formatSize(z.sizeBytes)}" +
                                    (if (z.onSdCard) " · SD card" else " · phone storage") + "\n${z.fileName}",
                                style = MaterialTheme.typography.bodySmall,
                                modifier = Modifier.weight(1f),
                            )
                            TextButton(enabled = !busy, onClick = { scope.launch { message = zim.remove(z.file) } }) {
                                Text("Remove")
                            }
                        }
                    }
                    s.problems.forEach {
                        Text(it, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.error)
                    }
                }
                else -> Text(
                    when (s) {
                        is ZimState.NoZim -> "None added. Add a Kiwix .zim file (e.g. offline Wikipedia) and Ask " +
                            "will search it alongside your library, citing the articles it uses. Several can be added. " +
                            "Large files can instead be copied over USB into ${zim.folder().absolutePath}" +
                            (sd?.let { " or, on the SD card, ${it.dir.absolutePath}" } ?: "") + ", then Rescan."
                        is ZimState.Copying -> "Copying into BASTION's reference folder... ${TextUtil.formatSize(s.copiedBytes)}" +
                            (s.totalBytes?.let { " of ${TextUtil.formatSize(it)}" } ?: "")
                        is ZimState.Opening -> "Opening…"
                        is ZimState.Failed -> s.reason
                        is ZimState.Ready -> ""
                    },
                    style = MaterialTheme.typography.bodyMedium,
                )
            }
            (state as? ZimState.Copying)?.let { c ->
                val total = c.totalBytes
                if (total != null && total > 0) LinearProgressIndicator(progress = { c.copiedBytes.toFloat() / total }, modifier = Modifier.fillMaxWidth())
                else LinearProgressIndicator(Modifier.fillMaxWidth())
            }
            if (state is ZimState.Opening) LinearProgressIndicator(Modifier.fillMaxWidth())
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                OutlinedButton(enabled = !busy, onClick = { pick(false) }) { Text("Add ZIM") }
                if (sd != null) OutlinedButton(enabled = !busy, onClick = { pick(true) }) { Text("Add to SD card") }
                TextButton(enabled = !busy, onClick = {
                    message = null
                    scope.launch { zim.restore(); message = "Rescanned the reference folders." }
                }) { Text("Rescan") }
            }
            message?.let {
                Text(it, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
        }
    }
}

