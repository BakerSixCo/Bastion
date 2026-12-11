package com.bastion.terminal.security

/** A foreground session measured in elapsed time, including time spent asleep. */
internal class PinSession {
    private var expiresAt: Long? = null

    fun open(now: Long) { expiresAt = now + TIMEOUT_MS }
    fun lock() { expiresAt = null }
    fun remaining(now: Long): Long = expiresAt?.let { (it - now).coerceAtLeast(0) } ?: 0

    fun interact(now: Long) {
        if (remaining(now) > 0) open(now) else lock()
    }

    companion object {
        const val TIMEOUT_MS = 5 * 60_000L
    }
}

/** Persist this state as a unit. Boot counts distinguish elapsed-time epochs. */
internal data class PinThrottle(
    val failures: Int = 0,
    val until: Long = 0,
    val boot: Int = -1,
    val recordedAt: Long = 0,
) {
    fun current(now: Long, bootCount: Int): PinThrottle {
        if (until == 0L) return this
        if (boot != bootCount || now < recordedAt) {
            // A reboot must not erase an outstanding penalty or retain the previous boot's clock.
            return copy(until = now + penalty(failures), boot = bootCount, recordedAt = now)
        }
        return if (now >= until) copy(until = 0) else this
    }

    fun failed(now: Long, bootCount: Int): PinThrottle {
        val next = (failures + 1).coerceAtMost(MAX_FAILURES)
        val delay = penalty(next)
        return PinThrottle(next, if (delay == 0L) 0 else now + delay, bootCount, now)
    }

    fun secondsLeft(now: Long): Long = ((until - now + 999) / 1000).coerceAtLeast(0)

    private fun penalty(count: Int): Long = if (count < 5) 0 else 30_000L shl (count - 5)

    companion object {
        private const val MAX_FAILURES = 11
    }
}
