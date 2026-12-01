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
import com.bastion.terminal.ai.AiState
import com.bastion.terminal.device.DeviceManager
import com.bastion.terminal.ai.LocalAi
import com.bastion.terminal.kiwix.ZimLibrary
import com.bastion.terminal.kiwix.ZimState
import com.bastion.terminal.data.LibraryStore
import com.bastion.terminal.hw.DeviceCheckScreen
import kotlinx.coroutines.launch
import com.bastion.terminal.data.TextUtil

private data class CompanionApp(val label: String, val pkg: String, val role: String)

private val COMPANIONS = listOf(
    CompanionApp("Kiwix", "org.kiwix.kiwixmobile", "Offline ZIM library (Wikipedia and more)"),
    CompanionApp("Meshtastic", "com.geeksville.mesh", "LoRa mesh messaging — needs external radio hardware"),
    CompanionApp("ATAK-CIV", "com.atakmap.app.civ", "Tactical mapping"),
    CompanionApp("F-Droid", "org.fdroid.fdroid", "App store for free, open-source apps — needs internet or another phone nearby"),
)

@Composable
fun HomeScreen(modifier: Modifier = Modifier, onEmergency: () -> Unit = {}) {
    val ctx = LocalContext.current
    val setup = rememberSetupStatus()
    var showGuide by androidx.compose.runtime.saveable.rememberSaveable { mutableStateOf(false) }
    var showPhoneCheck by androidx.compose.runtime.saveable.rememberSaveable { mutableStateOf(false) }
    if (showGuide) {
        androidx.compose.foundation.layout.Box(modifier) { SetupGuide(setup, onClose = { showGuide = false }) }
        return
    }
    if (showPhoneCheck) {
        DeviceCheckScreen(modifier, onClose = { showPhoneCheck = false })
        return
    }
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

    Column(
        modifier
            .fillMaxSize()
            .verticalScroll(rememberScrollState())
            .padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        // First thing on Home: one tap to the emergency guides (docs/field-guide-design.md §2).
        EmergencyButton(onEmergency)

        Text("BASTION", style = MaterialTheme.typography.headlineLarge)
        Text(
            "Off-grid field terminal — v0.1",
            style = MaterialTheme.typography.bodyMedium,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
        )

        // Apps first, like any home screen (owner 12-01: the new apps were below nine setup cards).
        PhoneAndTextCard()
        CompanionAppsCard()

        SetupCard(setup, onOpen = { showGuide = true })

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

        SecurityCard()

        ScreenCard()

        DeviceCard()
        OutlinedButton(onClick = { showPhoneCheck = true }) { Text("Phone check") }

        val freeBytes = remember { StatFs(ctx.filesDir.path).availableBytes }
        StatusCard(
            title = "Storage",
            ok = freeBytes > 500_000_000L,
            body = "${TextUtil.formatSize(freeBytes)} free in app storage.",
        )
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

/**
 * Calls and texts go through the phone's own Phone and Messages apps; BASTION never dials or sends SMS itself. BASTION
 * is the home screen on a set-up phone, so these buttons are how someone reaches them (owner on the S24+, 11-30).
 */
/** Kit companion apps (Kiwix, Meshtastic, ATAK, F-Droid) with an Open button each. */
@Composable
private fun CompanionAppsCard() {
    val ctx = LocalContext.current
    Card {
        Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
            Text("Companion apps", style = MaterialTheme.typography.titleMedium)
            COMPANIONS.forEach { comp ->
                // The same app published outside the Play Store has a different package name.
                val altPkg = when (comp.pkg) {
                    "org.kiwix.kiwixmobile" -> "org.kiwix.kiwixmobile.standalone"
                    else -> null
                }
                val launch = remember(comp.pkg) {
                    ctx.packageManager.getLaunchIntentForPackage(comp.pkg)
                        ?: altPkg?.let { ctx.packageManager.getLaunchIntentForPackage(it) }
                }
                Row(
                    Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.SpaceBetween,
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Column(Modifier.weight(1f)) {
                        Text(comp.label, style = MaterialTheme.typography.bodyLarge)
                        Text(
                            comp.role,
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                    }
                    if (launch != null) {
                        TextButton(onClick = { ctx.startActivity(launch) }) { Text("Open") }
                    } else {
                        Text(
                            "not installed",
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                    }
                }
            }
            Text(
                "“Open” only launches the app. No live data integration exists yet; " +
                    "when one does, its exact capabilities will be documented here.",
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
    }
}

@Composable
private fun PhoneAndTextCard() {
    val ctx = LocalContext.current
    var missing by remember { mutableStateOf<String?>(null) }
    var tick by remember { mutableIntStateOf(0) }
    var picking by remember { mutableStateOf(false) }
    val added = remember(tick) {
        DeviceManager.addedApps(ctx).map { DeviceManager.appLabel(ctx, it) to it }.sortedBy { it.first.lowercase() }
    }
    fun open(intent: Intent?, what: String) {
        missing = try {
            if (intent == null) "$what is not available on this phone." else { ctx.startActivity(intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); null }
        } catch (_: ActivityNotFoundException) {
            "No $what app is available on this phone."
        } catch (_: SecurityException) {
            "No $what app is available on this phone."
        }
    }
    Card {
        Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
            Text("Phone, texts and settings", style = MaterialTheme.typography.titleMedium)
            Text(
                "Opens this phone's own Phone, Messages and Settings apps. Calls and texts need a cell signal; " +
                    "BASTION does not call or text.",
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
            Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                OutlinedButton(
                    onClick = { open(Intent(Intent.ACTION_DIAL), "phone") },
                    modifier = Modifier.heightIn(min = 48.dp),
                ) { Text("Phone") }
                OutlinedButton(
                    onClick = { open(Intent.makeMainSelectorActivity(Intent.ACTION_MAIN, Intent.CATEGORY_APP_MESSAGING), "messaging") },
                    modifier = Modifier.heightIn(min = 48.dp),
                ) { Text("Messages") }
                OutlinedButton(
                    onClick = { open(Intent(android.provider.Settings.ACTION_SETTINGS), "settings") },
                    modifier = Modifier.heightIn(min = 48.dp),
                ) { Text("Settings") }
            }
            // Apps the user added: kept when other apps are hidden and allowed when the phone is locked to BASTION.
            added.forEach { (label, pkg) ->
                Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
                    Text(label, Modifier.weight(1f), style = MaterialTheme.typography.bodyLarge)
                    TextButton(
                        onClick = { open(ctx.packageManager.getLaunchIntentForPackage(pkg), label) },
                        modifier = Modifier.heightIn(min = 48.dp),
                    ) { Text("Open") }
                    TextButton(
                        onClick = { missing = DeviceManager.removeApp(ctx, pkg); tick++ },
                        modifier = Modifier.heightIn(min = 48.dp),
                    ) { Text("Remove") }
                }
            }
            OutlinedButton(onClick = { picking = true }, modifier = Modifier.heightIn(min = 48.dp)) { Text("Add app") }
            missing?.let { Text(it, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant) }
        }
    }
    if (picking) {
        val choices = remember { DeviceManager.addableApps(ctx) }
        AlertDialog(
            onDismissRequest = { picking = false },
            title = { Text("Add an app") },
            text = {
                Column(Modifier.verticalScroll(rememberScrollState())) {
                    if (choices.isEmpty()) Text("No other apps are installed. Install one with F-Droid first.")
                    choices.forEach { (label, pkg) ->
                        TextButton(
                            onClick = { missing = DeviceManager.addApp(ctx, pkg); picking = false; tick++ },
                            modifier = Modifier.fillMaxWidth().heightIn(min = 48.dp),
                        ) { Text(label, Modifier.fillMaxWidth()) }
                    }
                }
            },
            confirmButton = { TextButton(onClick = { picking = false }) { Text("Cancel") } },
        )
    }
}
