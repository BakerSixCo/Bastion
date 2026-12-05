package com.bastion.terminal.mesh

internal object MeshAuth {
    const val WARNING = "Approved radios are matched by name; anyone with the channel key can use a name. " +
        "The node ID is what Meshtastic reports. Locate and pin require a PKI-encrypted direct message " +
        "from an approved node. Older radios without PKI cannot use these actions."
    private val nodePattern = Regex("![0-9a-fA-F]{8}")

    fun nodeId(key: String?): String? = key?.takeIf(nodePattern::matches)?.lowercase()
        ?.takeUnless { it == "!00000000" || it == "!ffffffff" }

    // Meshtastic Android v2.8.5: MeshNotificationManagerImpl.kt:1191 sets shortcutId to contactKey.
    // MeshDataMapper.kt:44 selects the PKI channel, and NodeAddress.kt:50,64 encode it as 8 + node ID.
    fun authenticatedNodeId(key: String?, shortcutId: String?): String? =
        nodeId(key)?.takeIf { shortcutId == "8$it" }

    fun directMessage(groupConversation: Boolean, channel: String, senderNamed: Boolean): Boolean =
        !groupConversation && channel.isBlank() && senderNamed

    sealed interface Offer {
        data class Allowed(val actionNodeId: String?) : Offer
        data class NeedsApproval(val nodeId: String?, val action: Boolean) : Offer
        data object ChannelAction : Offer
        data object MissingNode : Offer
        data object UnauthenticatedAction : Offer
        data object PublicBroadcast : Offer
    }

    fun offer(
        command: MeshAutoResponder.Command, direct: Boolean, publicChannel: Boolean, rawId: String?,
        shortcutId: String?, publicAllowed: () -> Boolean, approvedName: () -> Boolean, approvedNode: (String) -> Boolean,
    ): Offer {
        val action = command !is MeshAutoResponder.Command.Ask
        if (action && !direct) return Offer.ChannelAction
        if (action && nodeId(rawId) == null) return Offer.MissingNode
        val id = authenticatedNodeId(rawId, shortcutId).takeIf { direct }
        if (action && id == null) return Offer.UnauthenticatedAction
        if (!direct && publicChannel && !publicAllowed()) return Offer.PublicBroadcast
        val approvedId = id?.takeIf(approvedNode)
        if (action && approvedId == null) return Offer.NeedsApproval(id, action = true)
        if (!action && !approvedName()) return Offer.NeedsApproval(id, action = false)
        return Offer.Allowed(approvedId)
    }

    fun sameName(expected: String, received: String): Boolean =
        expected.isNotBlank() && expected.trim().equals(received.trim(), ignoreCase = true)

    fun <T> exactContact(name: String, contacts: List<T>, callsign: (T) -> String): T? =
        contacts.singleOrNull { contact ->
            val whole = callsign(contact)
            val parts = whole.split(" - ", limit = 2)
            sameName(whole, name) || parts.any { sameName(it, name) }
        }
}

internal class AutomaticTransmitBudget(private val limit: Int = 6, private val windowMs: Long = 600_000) {
    class Answer { internal var reserved = false }

    private val attempts = ArrayDeque<Long>()

    @Synchronized
    fun reserve(answer: Answer, now: Long): Boolean {
        if (answer.reserved) return true
        while (attempts.isNotEmpty() && now - attempts.first() >= windowMs) attempts.removeFirst()
        if (attempts.size >= limit) return false
        attempts.addLast(now)
        answer.reserved = true
        return true
    }
}
