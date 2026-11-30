package com.bastion.terminal.mesh

import android.app.Notification
import android.app.RemoteInput
import android.content.Context
import android.content.Intent
import android.os.Bundle
import com.bastion.terminal.ai.Card

internal object MeshReply {
    fun canSend(text: String): Boolean =
        text.isNotBlank() && MeshBridge.byteLength(text) <= MeshBridge.MAX_BYTES

    fun action(notification: Notification): Notification.Action? =
        notification.actions?.firstOrNull {
            !it.remoteInputs.isNullOrEmpty() && it.actionIntent?.creatorPackage == MeshBridge.MESHTASTIC_PACKAGE
        }

    fun send(context: Context, action: Notification.Action, text: String) {
        require(canSend(text)) { "Invalid mesh reply length" }
        val inputs = requireNotNull(action.remoteInputs)
        val results = Bundle()
        inputs.forEach { results.putCharSequence(it.resultKey, text) }
        val intent = Intent()
        RemoteInput.addResultsToIntent(inputs, intent, results)
        action.actionIntent.send(context, 0, intent)
    }

    fun cardBody(card: Card): String? {
        val approved = card.answer + card.warnings
        if (card.radio.isEmpty() || card.radio.any { it.isBlank() || it !in approved }) return null
        return card.radio.mapIndexed { index, line -> "${index + 1}. $line" }
            .joinToString("\n", prefix = card.title + "\n")
    }

    fun cardText(card: Card): String? =
        cardBody(card)?.let { MeshBridge.split(it, 1) { _, _ -> "BASTION: " }?.singleOrNull() }
}
