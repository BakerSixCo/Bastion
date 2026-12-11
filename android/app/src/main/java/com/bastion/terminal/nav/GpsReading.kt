package com.bastion.terminal.nav

/** GPS availability and the most recent reading. A fix from before Location was turned off is historical. */
internal data class GpsReading(
    val enabled: Boolean,
    val permitted: Boolean,
    val fix: Nav.Fix? = null,
    val lastFix: Nav.Fix? = null,
) {
    fun withAvailability(enabled: Boolean, permitted: Boolean): GpsReading =
        copy(enabled = enabled, permitted = permitted, fix = fix?.takeIf { enabled && permitted })

    fun withFix(fix: Nav.Fix): GpsReading =
        if (enabled && permitted) copy(fix = fix, lastFix = fix) else this

    val status: Status
        get() = when {
            !enabled -> Status.OFF
            !permitted -> Status.NO_PERMISSION
            fix == null -> Status.WAITING
            else -> Status.FIX
        }

    enum class Status(val notice: String?) {
        OFF("Location is off"),
        NO_PERMISSION("Location not allowed"),
        WAITING("Waiting for GPS…"),
        FIX(null),
    }

    companion object {
        const val FIRST_FIX = "Without online GPS assistance, a first fix can take several minutes outdoors under open sky."
    }
}
