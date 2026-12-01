package com.bastion.terminal.mesh.pod

import android.content.Context
import android.hardware.usb.UsbDevice
import android.hardware.usb.UsbManager
import com.hoho.android.usbserial.driver.UsbSerialPort
import com.hoho.android.usbserial.driver.UsbSerialProber
import java.io.IOException

/**
 * The pod radio on the phone's USB-C port (gap plan 3.4): Android USB host + usb-serial-for-android, the standard
 * library (CDC-ACM for the nRF52840 boards such as the Wio Tracker L1 Pro and RAK4631; CP210x, CH34x, FTDI for others).
 * No Bluetooth, no network, no new permission: Android asks the person once per device.
 *
 * **Not tested**: compiles only until a radio is plugged in (the two L1 Pros are on order).
 */
class UsbPodTransport(private val context: Context, private val device: UsbDevice) : PodTransport {
    override val label = "USB"
    private var port: UsbSerialPort? = null

    override fun open() {
        val usb = context.getSystemService(UsbManager::class.java) ?: throw IOException("This phone has no USB host support.")
        if (!usb.hasPermission(device)) throw IOException("Android has not allowed BASTION to use this USB device yet.")
        val driver = UsbSerialProber.getDefaultProber().probeDevice(device) ?: throw IOException("This USB device is not a serial radio.")
        val connection = usb.openDevice(device) ?: throw IOException("Android could not open the USB device.")
        val p = driver.ports.firstOrNull() ?: run { connection.close(); throw IOException("The USB device has no serial port.") }
        try {
            p.open(connection)
            // Native-USB boards ignore the rate; boards with a USB chip need it (Meshtastic's serial default).
            p.setParameters(BAUD, 8, UsbSerialPort.STOPBITS_1, UsbSerialPort.PARITY_NONE)
            // nRF52 USB serial only sends once the host raises DTR.
            runCatching { p.setDTR(true) }
        } catch (e: IOException) {
            runCatching { p.close() }
            throw e
        }
        port = p
    }

    override fun read(buf: ByteArray, timeoutMs: Int): Int =
        (port ?: throw IOException("The pod is not open.")).read(buf, timeoutMs.coerceAtLeast(1))

    override fun write(bytes: ByteArray) =
        (port ?: throw IOException("The pod is not open.")).write(bytes, WRITE_TIMEOUT_MS)

    override fun close() {
        runCatching { port?.close() }
        port = null
    }

    companion object {
        const val BAUD = 115_200
        const val WRITE_TIMEOUT_MS = 2_000

        /** Plugged-in USB devices that look like a serial radio. */
        fun candidates(context: Context): List<UsbDevice> {
            val usb = context.getSystemService(UsbManager::class.java) ?: return emptyList()
            val prober = UsbSerialProber.getDefaultProber()
            return usb.deviceList.values.filter { prober.probeDevice(it) != null }
        }
    }
}
