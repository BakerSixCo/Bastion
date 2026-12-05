package com.bastion.terminal.mesh

internal object MeshAuth {
    const val WARNING = "Approved radios are matched by name; anyone with the channel key can use a name."

    fun directMessage(groupConversation: Boolean, channel: String, senderNamed: Boolean): Boolean =
        !groupConversation && channel.isBlank() && senderNamed

    fun allows(command: MeshAutoResponder.Command, direct: Boolean): Boolean =
        direct || command is MeshAutoResponder.Command.Ask

    fun sameName(expected: String, received: String): Boolean =
        expected.isNotBlank() && expected.trim().equals(received.trim(), ignoreCase = true)

    fun <T> exactContact(name: String, contacts: List<T>, callsign: (T) -> String): T? =
        contacts.singleOrNull { sameName(callsign(it), name) }
}

internal class AutomaticTransmitBudget(private val limit: Int = 6, private val windowMs: Long = 600_000) {
    private val attempts = ArrayDeque<Long>()

    @Synchronized
    fun reserve(now: Long): Boolean {
        while (attempts.isNotEmpty() && now - attempts.first() >= windowMs) attempts.removeFirst()
        if (attempts.size >= limit) return false
        attempts.addLast(now)
        return true
    }
}
