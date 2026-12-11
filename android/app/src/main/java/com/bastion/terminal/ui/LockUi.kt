package com.bastion.terminal.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.unit.dp
import com.bastion.terminal.device.DeviceManager
import com.bastion.terminal.data.LibraryStore
import com.bastion.terminal.mesh.MeshInbox
import com.bastion.terminal.security.AppLock
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

@Composable
private fun PinField(value: String, onChange: (String) -> Unit, label: String) {
    OutlinedTextField(
        value = value,
        onValueChange = { v -> onChange(v.filter { it.isDigit() }.take(12)) },
        label = { Text(label) },
        singleLine = true,
        visualTransformation = PasswordVisualTransformation(),
        keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.NumberPassword),
        modifier = Modifier.fillMaxWidth(),
    )
}

/** Shown before anything else when an app PIN is set. */
@Composable
fun LockScreen() {
    SecureScreen()
    val ctx = LocalContext.current
    var pin by remember { mutableStateOf("") }
    var note by remember { mutableStateOf<String?>(null) }
    var resetRequested by remember { mutableStateOf(false) }
    var submitting by remember { mutableStateOf(false) }
    val scope = rememberCoroutineScope()
    val libraryStatus by remember { LibraryStore.get(ctx) }.bulkStatus.collectAsState()
    val inboxStatus by MeshInbox.encryptionStatus.collectAsState()
    Column(
        Modifier.fillMaxSize().padding(32.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp, Alignment.CenterVertically),
    ) {
        Text("BASTION", style = MaterialTheme.typography.headlineLarge)
        if (libraryStatus.startsWith("Encrypting ") || libraryStatus.startsWith("Could not open the encrypted ")) {
            Text(libraryStatus, style = MaterialTheme.typography.bodySmall)
        }
        if (inboxStatus.isNotEmpty()) Text(inboxStatus, style = MaterialTheme.typography.bodySmall)
        if (resetRequested) {
            Text("Factory reset requested.")
        } else {
            PinField(pin, { if (!submitting) { pin = it; note = null } }, "PIN")
            Button(
                enabled = pin.length >= 4 && !submitting,
                onClick = {
                    submitting = true
                    val submitted = pin
                    scope.launch {
                        val result = withContext(Dispatchers.IO) {
                            AppLock.submit(ctx, submitted).also {
                                // A successful wipe must restart even if the lock screen is disposed during it.
                                if (it == AppLock.Result.WIPED || it == AppLock.Result.RESET_FAILED) {
                                    withContext(Dispatchers.Main + kotlinx.coroutines.NonCancellable) {
                                        AppLock.restartAfterWipe(ctx, resetFailed = it == AppLock.Result.RESET_FAILED)
                                    }
                                }
                            }
                        }
                        submitting = false
                        pin = ""
                        when (result) {
                            AppLock.Result.OPEN, AppLock.Result.WIPED, AppLock.Result.RESET_FAILED -> Unit
                            AppLock.Result.WIPE_FAILED ->
                                note = "BASTION could not finish the wipe. Enter the wipe PIN again to retry."
                            AppLock.Result.RESET_REQUESTED -> {
                                note = null
                                resetRequested = true
                            }
                            AppLock.Result.WRONG, AppLock.Result.LOCKED_OUT -> {
                                val seconds = AppLock.lockedForSeconds(ctx)
                                note = if (seconds > 0) "Too many tries. Wait $seconds s." else "Wrong PIN."
                            }
                        }
                    }
                },
            ) { Text("Open") }
            note?.let { Text(it, color = MaterialTheme.colorScheme.error, style = MaterialTheme.typography.bodySmall) }
        }
    }
}

/** Home card: set, change or remove the app PIN and the wipe PIN. */
@Composable
fun SecurityCard() {
    val ctx = LocalContext.current
    var tick by remember { mutableIntStateOf(0) }
    val hasApp = remember(tick) { AppLock.hasAppPin(ctx) }
    val hasWipe = remember(tick) { AppLock.hasWipePin(ctx) }
    val wipeDescription = AppLock.wipeDescription(DeviceManager.isOwner(ctx))
    val inboxStatus by MeshInbox.encryptionStatus.collectAsState()
    var dialog by remember { mutableStateOf<String?>(null) } // "app" | "wipe" | "remove"
    var message by remember { mutableStateOf<String?>(null) }

    Card {
        Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
            StatusTitle("App lock", hasApp, okWord = "on", notWord = "off")
            Text(
                if (hasApp) "BASTION locks when you leave it or after 5 minutes without interaction."
                else "No PIN. Anyone who opens this phone can open BASTION.",
                style = MaterialTheme.typography.bodyMedium,
            )
            if (hasWipe) Text(wipeDescription, style = MaterialTheme.typography.bodyMedium)
            if (inboxStatus.isNotEmpty()) Text(inboxStatus, style = MaterialTheme.typography.bodySmall)
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                OutlinedButton(onClick = { message = null; dialog = "app" }) { Text(if (hasApp) "Change PIN" else "Set PIN") }
                if (hasApp) OutlinedButton(onClick = { message = null; dialog = "wipe" }) {
                    Text(if (hasWipe) "Change wipe PIN" else "Set wipe PIN")
                }
                if (hasApp) TextButton(onClick = { message = null; dialog = "remove" }) { Text("Remove") }
            }
            if (hasApp && hasWipe) TextButton(onClick = { message = null; dialog = "unwipe" }) { Text("Remove wipe PIN") }
            message?.let { Text(it, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.primary) }
        }
    }

    dialog?.let { kind ->
        var current by remember(kind) { mutableStateOf("") }
        var a by remember(kind) { mutableStateOf("") }
        var b by remember(kind) { mutableStateOf("") }
        var err by remember(kind) { mutableStateOf<String?>(null) }
        AlertDialog(
            onDismissRequest = { dialog = null },
            title = { Text(when (kind) { "app" -> "App PIN"; "wipe" -> "Wipe PIN"; "unwipe" -> "Remove wipe PIN"; else -> "Remove PINs" }) },
            text = {
                Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
                    if (kind == "wipe") Text(
                        "$wipeDescription Choose a PIN that differs from your app PIN and that you won't type by accident.",
                        style = MaterialTheme.typography.bodySmall,
                    )
                    if (kind == "unwipe") Text(
                        "Your app PIN stays. Afterwards no PIN erases BASTION's data.",
                        style = MaterialTheme.typography.bodySmall,
                    )
                    if (hasApp) PinField(current, { current = it; err = null }, "Current app PIN")
                    if (kind != "remove" && kind != "unwipe") {
                        PinField(a, { a = it; err = null }, "New PIN (4–12 digits)")
                        PinField(b, { b = it; err = null }, "Repeat")
                    }
                    err?.let { Text(it, color = MaterialTheme.colorScheme.error, style = MaterialTheme.typography.bodySmall) }
                }
            },
            confirmButton = {
                TextButton(onClick = {
                    // Changing anything needs the current app PIN (a wipe PIN typed here does NOT wipe).
                    if (hasApp && AppLock.confirm(ctx, current) != AppLock.Result.OPEN) {
                        val seconds = AppLock.lockedForSeconds(ctx)
                        err = if (seconds > 0) "Too many tries. Wait $seconds s." else "Current PIN is wrong."
                        return@TextButton
                    }
                    when (kind) {
                        "remove" -> { AppLock.clearPins(ctx); message = "PINs removed." }
                        "unwipe" -> { AppLock.clearWipePin(ctx); message = "Wipe PIN removed. Your app PIN is unchanged." }
                        else -> {
                            if (!AppLock.validPin(a)) { err = "Use 4 to 12 digits."; return@TextButton }
                            if (a != b) { err = "The two entries don't match."; return@TextButton }
                            if (kind == "app") {
                                if (hasWipe && AppLock.isWipePin(ctx, a)) { err = "That is your wipe PIN. Choose a different one."; return@TextButton }
                                AppLock.setAppPin(ctx, a); message = "App PIN set."
                            } else {
                                if (!AppLock.setWipePin(ctx, a)) { err = "It must differ from the app PIN."; return@TextButton }
                                message = "Wipe PIN set."
                            }
                        }
                    }
                    tick++; dialog = null
                }) { Text("Save") }
            },
            dismissButton = { TextButton(onClick = { dialog = null }) { Text("Cancel") } },
        )
    }
}
