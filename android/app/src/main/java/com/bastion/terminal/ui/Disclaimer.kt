package com.bastion.terminal.ui

import android.annotation.SuppressLint
import android.content.Context
import androidx.activity.compose.BackHandler
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.selection.toggleable
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.unit.dp
import androidx.core.content.pm.PackageInfoCompat
import com.bastion.terminal.R
import java.security.MessageDigest
import java.text.DateFormat
import java.util.Date
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

internal object Disclaimer {
    const val PREFS = "disclaimer"
    fun required(accepted: Int, current: Int) = accepted < current
    fun prefs(context: Context) = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
    fun required(context: Context) = required(
        prefs(context).getInt("text_version", 0), context.resources.getInteger(R.integer.disclaimer_version),
    )
    fun hash(text: String) = MessageDigest.getInstance("SHA-256")
        .digest(text.toByteArray(Charsets.UTF_8)).joinToString("") { "%02x".format(it) }
    // The KTX edit(commit = true) {} drops commit()'s result; consent is recorded only if the write succeeded.
    @SuppressLint("UseKtx")
    fun accept(context: Context): Boolean {
        val info = context.packageManager.getPackageInfo(context.packageName, 0)
        val text = context.getString(R.string.disclaimer_short) + "\n\n" + context.getString(R.string.disclaimer_terms)
        return prefs(context).edit()
            .putInt("text_version", context.resources.getInteger(R.integer.disclaimer_version))
            .putString("text_sha256", hash(text))
            .putLong("version_code", PackageInfoCompat.getLongVersionCode(info))
            .putString("version_name", info.versionName.orEmpty())
            .putLong("accepted_at", System.currentTimeMillis())
            .commit()
    }
}

@Composable
internal fun DisclaimerGate(onAccepted: () -> Unit) {
    var emergency by rememberSaveable { mutableStateOf(false) }
    Surface(Modifier.fillMaxSize()) {
        Box(Modifier.safeDrawingPadding()) {
            if (emergency) {
                EmergencyScreen(approvedOnly = true, onClose = { emergency = false })
            } else {
                BackHandler { }
                DisclaimerConsent(onEmergency = { emergency = true }, onAccepted = onAccepted)
            }
        }
    }
}

@Composable
private fun DisclaimerConsent(onEmergency: () -> Unit, onAccepted: () -> Unit) {
    val context = LocalContext.current
    val scroll = rememberScrollState()
    var checked by rememberSaveable { mutableStateOf(false) }
    var readToEnd by rememberSaveable { mutableStateOf(false) }
    var saving by remember { mutableStateOf(false) }
    var failed by remember { mutableStateOf(false) }
    val scope = rememberCoroutineScope()
    val atEnd = scroll.maxValue != Int.MAX_VALUE && !scroll.canScrollForward
    LaunchedEffect(atEnd) { if (atEnd) readToEnd = true }
    Column(Modifier.fillMaxSize().padding(horizontal = 16.dp)) {
        Button(
            onClick = onEmergency,
            modifier = Modifier.heightIn(min = 48.dp),
            colors = ButtonDefaults.buttonColors(containerColor = EmergencyRed, contentColor = androidx.compose.ui.graphics.Color.White),
        ) { Text("Emergency guides") }
        Column(Modifier.weight(1f).verticalScroll(scroll), verticalArrangement = Arrangement.spacedBy(12.dp)) {
            Text("Before you use BASTION", style = MaterialTheme.typography.headlineSmall)
            DisclaimerText()
            Row(
                Modifier.fillMaxWidth().heightIn(min = 48.dp)
                    .toggleable(checked, role = Role.Checkbox, onValueChange = { checked = it }),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Checkbox(checked = checked, onCheckedChange = null)
                Text("I have read and agree to these terms")
            }
            Button(enabled = checked && (readToEnd || atEnd) && !saving, onClick = {
                saving = true
                scope.launch {
                    val recorded = withContext(Dispatchers.IO) { Disclaimer.accept(context) }
                    saving = false
                    failed = !recorded
                    if (recorded) onAccepted()
                }
            }, modifier = Modifier.heightIn(min = 48.dp)) { Text("I agree") }
            if (failed) Text("Could not save acceptance.", color = MaterialTheme.colorScheme.error)
        }
    }
}

@Composable
private fun DisclaimerText() {
    Text(stringResource(R.string.disclaimer_short))
    stringResource(R.string.disclaimer_terms).lineSequence().forEach { Text(it) }
}

@Composable
internal fun DisclaimerLegal() {
    var show by rememberSaveable { mutableStateOf(false) }
    TextButton(onClick = { show = true }, modifier = Modifier.heightIn(min = 48.dp)) { Text("Legal") }
    if (show) {
        val prefs = Disclaimer.prefs(LocalContext.current)
        val time = prefs.getLong("accepted_at", 0)
        AlertDialog(
            onDismissRequest = { show = false },
            title = { Text("Legal") },
            text = {
                Column(Modifier.verticalScroll(rememberScrollState()), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                    if (time > 0) {
                        Text("Accepted " + DateFormat.getDateTimeInstance().format(Date(time)))
                        Text("BASTION " + prefs.getString("version_name", "").orEmpty())
                    }
                    DisclaimerText()
                }
            },
            confirmButton = { TextButton(onClick = { show = false }) { Text("Close") } },
        )
    }
}
