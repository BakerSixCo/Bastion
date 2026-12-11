package com.bastion.terminal.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import com.bastion.terminal.ai.CardStore
import com.bastion.terminal.mesh.MeshAutoResponder
import com.bastion.terminal.mesh.MeshBridge
import com.bastion.terminal.mesh.MeshInboxService
import com.bastion.terminal.mesh.MeshMessage
import com.bastion.terminal.mesh.MeshReply

@Composable
internal fun MeshReplyDialog(
    message: MeshMessage,
    target: MeshInboxService.ReplyTarget?,
    onDismiss: () -> Unit,
) {
    val context = LocalContext.current
    val liveReplies by MeshInboxService.replyTargets.collectAsState()
    val approved = remember(context) {
        CardStore.get(context).mapNotNull { card -> MeshReply.cardText(card)?.let { card.title to it } }
    }
    var typed by remember { mutableStateOf("") }
    var picked by remember { mutableStateOf<String?>(null) }
    var picking by remember { mutableStateOf(false) }
    var handedOff by remember { mutableStateOf(false) }
    var unavailable by remember { mutableStateOf(false) }
    var shareError by remember { mutableStateOf(false) }
    val text = picked ?: typed
    val bytes = MeshBridge.byteLength(text)
    val replyAvailable = !unavailable && target != null && liveReplies.singleOrNull { it.matches(message) } == target
    val destination = message.channel.ifBlank { message.sender }

    AlertDialog(
        properties = androidx.compose.ui.window.DialogProperties(securePolicy = androidx.compose.ui.window.SecureFlagPolicy.SecureOn),
        onDismissRequest = onDismiss,
        title = { Text("Reply to $destination") },
        text = {
            Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                if (target?.direct != true && MeshAutoResponder.isPublicChannel(message.channel)) {
                    Text("Public channel. Anyone in range may read your reply.", color = MaterialTheme.colorScheme.error)
                }
                OutlinedTextField(
                    value = text,
                    onValueChange = {
                        typed = it
                        handedOff = false
                        shareError = false
                    },
                    label = { Text("Reply") },
                    readOnly = picked != null,
                    minLines = 2,
                    maxLines = 4,
                    isError = bytes > MeshBridge.MAX_BYTES,
                    modifier = Modifier.fillMaxWidth(),
                )
                Text(
                    "$bytes / ${MeshBridge.MAX_BYTES} bytes" +
                        if (bytes > MeshBridge.MAX_BYTES) " • Too long for one mesh message" else "",
                    style = MaterialTheme.typography.labelSmall,
                )
                if (picked != null) {
                    TextButton(onClick = { picked = null; handedOff = false }) { Text("Type a reply") }
                } else if (approved.isNotEmpty()) {
                    TextButton(onClick = { picking = true }) { Text("Choose approved radio text") }
                    DropdownMenu(expanded = picking, onDismissRequest = { picking = false }) {
                        approved.forEach { (title, radio) ->
                            DropdownMenuItem(text = { Text(title) }, onClick = {
                                picked = radio
                                picking = false
                                handedOff = false
                            })
                        }
                    }
                }
                if (handedOff) Text("Handed to Meshtastic")
                else if (!replyAvailable) Text("Meshtastic’s reply action is unavailable. Open Meshtastic to choose where to send.")
                if (shareError) Text("Could not open Meshtastic.", color = MaterialTheme.colorScheme.error)
            }
        },
        confirmButton = {
            when {
                handedOff -> TextButton(onClick = onDismiss) { Text("Done") }
                replyAvailable -> TextButton(
                    enabled = MeshReply.canSend(text),
                    onClick = {
                        handedOff = MeshInboxService.reply(message, target, text)
                        unavailable = !handedOff
                    },
                ) { Text("Send") }
                else -> TextButton(
                    enabled = MeshReply.canSend(text),
                    onClick = {
                        if (MeshBridge.share(context, text)) onDismiss() else shareError = true
                    },
                ) { Text("Open in Meshtastic") }
            }
        },
        dismissButton = { if (!handedOff) TextButton(onClick = onDismiss) { Text("Cancel") } },
    )
}
