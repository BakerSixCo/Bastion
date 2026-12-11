package com.bastion.terminal.device

import org.json.JSONObject
import java.security.MessageDigest

internal class KitApkPins private constructor(private val byFileHash: Map<String, Pin>) {
    internal data class Pin(val packageName: String, val certificate: String) {
        fun matches(packageName: String, currentSigners: List<String>): Boolean =
            this.packageName == packageName && currentSigners.singleOrNull() == certificate
    }

    fun find(fileHash: String): Pin? = byFileHash[fileHash]

    companion object {
        private val sha256 = Regex("[0-9a-f]{64}")

        fun parse(manifest: String): KitApkPins {
            val items = JSONObject(manifest).getJSONArray("items")
            val pins = buildMap {
                for (index in 0 until items.length()) {
                    val item = items.getJSONObject(index)
                    if (item.optString("kind") != "app") continue
                    val pkg = item.getString("package")
                    val cert = item.getString("signing_cert_sha256")
                    val hash = item.getString("sha256")
                    require(pkg.isNotBlank() && sha256.matches(cert) && sha256.matches(hash)) { "Incomplete APK pin" }
                    require(put(hash, Pin(pkg, cert)) == null) { "Duplicate APK hash" }
                }
            }
            require(pins.isNotEmpty()) { "No APK pins" }
            return KitApkPins(pins)
        }

        fun sha256(bytes: ByteArray): String = MessageDigest.getInstance("SHA-256").digest(bytes).hex()
        fun ByteArray.hex(): String = joinToString("") { "%02x".format(it) }
    }
}
