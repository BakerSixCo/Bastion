package com.bastion.terminal.mesh

internal object MeshAuth {
    const val WARNING = "Card questions use approved names. Locate and pin require an approved node ID in a direct message."
    private val nodePattern = Regex("![0-9a-fA-F]{8}")

    fun nodeId(key: String?): String? = key?.takeIf(nodePattern::matches)?.lowercase()
        ?.takeUnless { it == "!00000000" || it == "!ffffffff" }

    fun directMessage(groupConversation: Boolean, channel: String, senderNamed: Boolean): Boolean =
        !groupConversation && channel.isBlank() && senderNamed

    sealed interface Offer {
        data class Allowed(val actionNodeId: String?) : Offer
        data class NeedsApproval(val nodeId: String?, val action: Boolean) : Offer
        data object ChannelAction : Offer
        data object MissingNode : Offer
        data object PublicBroadcast : Offer
    }

    fun offer(
        command: MeshAutoResponder.Command, direct: Boolean, publicChannel: Boolean, rawId: String?,
        publicAllowed: () -> Boolean, approvedName: () -> Boolean, approvedNode: (String) -> Boolean,
    ): Offer {
        val action = command !is MeshAutoResponder.Command.Ask
        if (action && !direct) return Offer.ChannelAction
        val id = nodeId(rawId).takeIf { direct }
        if (action && id == null) return Offer.MissingNode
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
