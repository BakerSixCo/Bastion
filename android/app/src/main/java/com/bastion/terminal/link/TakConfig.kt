package com.bastion.terminal.link

import android.content.Context
import android.util.Base64
import com.bastion.terminal.data.TextUtil
import com.bastion.terminal.security.DataKey
import java.io.File
import java.io.InputStream
import java.io.ByteArrayOutputStream
import java.nio.file.Files
import java.util.Properties
import java.util.zip.ZipInputStream

/**
 * The connection details from the Meshtastic app's "Export TAK Data Package"
 * (.zip: a .pref with the address and certificate passwords, a client
 * certificate, a trust certificate). Kept in BASTION's private storage only.
 */
class TakConfig(
    val host: String, val port: Int, val clientP12: Certificate, val trustP12: Certificate,
    val clientPassword: String, val trustPassword: String,
) {
    class Certificate internal constructor(private val bytes: ByteArray) {
        fun inputStream(): InputStream = bytes.inputStream()
    }

    companion object {
        private const val PURPOSE = "TAK data package"
        private const val MAX_PACKAGE_BYTES = 2_000_000
        private fun dir(ctx: Context) = File(ctx.filesDir, "tak")
        private fun encrypted(ctx: Context) = File(dir(ctx), "config.properties.enc")
        private fun legacy(ctx: Context) = File(dir(ctx), "config.properties")
        private fun original(ctx: Context) = File(dir(ctx), "original.zip")

        internal fun exists(ctx: Context): Boolean = encrypted(ctx).isFile || legacy(ctx).isFile
        internal fun needsMigration(ctx: Context): Boolean = legacy(ctx).isFile || original(ctx).isFile
        internal fun canExport(ctx: Context): Boolean = original(ctx).isFile || encrypted(ctx).isFile

        /** Loopback only: BASTION's one network use is this phone's Meshtastic app, nothing else. */
        fun requireLoopback(host: String) {
            require(host == "127.0.0.1" || host == "localhost" || host == "::1") {
                "BASTION only connects to this phone (127.0.0.1); the package points at \"$host\"."
            }
        }

        fun load(ctx: Context): TakConfig? = read(ctx)?.let { props ->
            val host = props.getProperty("host")
            requireLoopback(host)
            TakConfig(
                host, props.getProperty("port").toInt(),
                Certificate(props.bytes("client")), Certificate(props.bytes("trust")),
                props.getProperty("clientPassword"), props.getProperty("trustPassword"),
            )
        }

        internal fun originalPackage(ctx: Context): ByteArray? =
            read(ctx)?.getProperty("original")?.let { Base64.decode(it, Base64.NO_WRAP) }

        private fun Properties.bytes(name: String): ByteArray = Base64.decode(getProperty(name), Base64.NO_WRAP)
        private fun Properties.putBytes(name: String, data: ByteArray) {
            setProperty(name, Base64.encodeToString(data, Base64.NO_WRAP))
        }

        private fun write(ctx: Context, props: Properties) {
            val output = ByteArrayOutputStream()
            props.store(output, null)
            DataKey.get(ctx).write(encrypted(ctx), PURPOSE, output.toByteArray())
        }

        /** The whole package publishes at once, so a stop cannot mix certificates from two imports. */
        private fun read(ctx: Context): Properties? = DataKey.get(ctx).access {
            val dir = dir(ctx)
            val legacy = legacy(ctx)
            val props = when {
                encrypted(ctx).isFile -> Properties().apply {
                    DataKey.get(ctx).read(encrypted(ctx), PURPOSE).inputStream().use(::load)
                }
                legacy.isFile -> Properties().apply {
                    legacy.inputStream().use(::load)
                    putBytes("client", File(dir, "client.p12").readBytes())
                    putBytes("trust", File(dir, "truststore.p12").readBytes())
                    if (original(ctx).isFile) putBytes("original", original(ctx).readBytes())
                    write(ctx, this)
                }
                // An interrupted old import can leave certificates without a configuration.
                else -> null
            }
            deleteLegacy(ctx)
            props
        }

        private fun deleteLegacy(ctx: Context) {
            for (name in listOf("config.properties", "client.p12", "truststore.p12", "original.zip")) {
                Files.deleteIfExists(File(dir(ctx), name).toPath())
            }
        }

        /** Imports a data package. Returns a plain-words result; throws nothing. */
        fun import(ctx: Context, zip: ByteArray): String = try {
            var pref: String? = null
            val files = HashMap<String, ByteArray>()
            ZipInputStream(zip.inputStream()).use { z ->
                var total = 0
                while (true) {
                    val e = z.nextEntry ?: break
                    if (e.isDirectory) continue
                    val bytes = TextUtil.readBounded(z, (MAX_PACKAGE_BYTES - total).toLong())
                        ?: error("package is too large to be a TAK data package")
                    total += bytes.size
                    val name = e.name.substringAfterLast('/')
                    if (name.endsWith(".pref")) pref = String(bytes, Charsets.UTF_8) else files[name] = bytes
                }
            }
            val xml = pref ?: error("no .pref file inside — is this a TAK data package?")
            fun entry(key: String) =
                Regex("key=\"$key\"[^>]*>([^<]*)<").find(xml)?.groupValues?.get(1)
            val connect = entry("connectString0") ?: error("no server address in the package")
            val parts = connect.split(':')
            val host = parts[0]
            val port = parts.getOrNull(1)?.toIntOrNull() ?: error("bad server address \"$connect\"")
            requireLoopback(host)
            val client = files[(entry("certificateLocation") ?: "client.p12").substringAfterLast('/')]
                ?: error("client certificate missing from the package")
            val trust = files[(entry("caLocation") ?: "truststore.p12").substringAfterLast('/')]
                ?: error("trust certificate missing from the package")
            DataKey.get(ctx).access {
                write(ctx, Properties().apply {
                    setProperty("host", host)
                    setProperty("port", port.toString())
                    setProperty("clientPassword", entry("clientPassword").orEmpty())
                    setProperty("trustPassword", entry("caPassword").orEmpty())
                    putBytes("client", client)
                    putBytes("trust", trust)
                    putBytes("original", zip)
                })
                deleteLegacy(ctx)
            }
            "Imported. Connecting to $host:$port."
        } catch (t: Throwable) {
            "Could not import: ${t.message ?: t.javaClass.simpleName}"
        }

        fun clear(ctx: Context) = DataKey.get(ctx).access {
            // Remove legacy first so a partially completed forget cannot restore it.
            deleteLegacy(ctx)
            Files.deleteIfExists(encrypted(ctx).toPath())
            File(ctx.cacheDir, "share/BASTION_ATAK_package.zip").delete()
        }
    }
}

/**
 * Makes the Meshtastic-exported TAK data package importable by ATAK.
 *
 * Found 2026-11-22 (Meshtastic Android 2.8.4, ATAK-CIV 5.5.1.8): the export
 * puts `manifest.xml` at the top of the zip, but ATAK only recognises
 * `MANIFEST/manifest.xml` and otherwise logs "not a datapackage" and ignores
 * the file without telling the user. This rewrites the zip with the manifest
 * in the right place; every other entry is copied unchanged. Pure JVM.
 */
object AtakPackage {
    fun repack(input: java.io.InputStream, output: java.io.OutputStream) {
        java.util.zip.ZipOutputStream(output).use { out ->
            ZipInputStream(input).use { z ->
                var total = 0
                while (true) {
                    val e = z.nextEntry ?: break
                    if (e.isDirectory) continue
                    val bytes = z.readBytes()
                    total += bytes.size
                    require(total < 2_000_000) { "package is too large to be a TAK data package" }
                    val name = if (e.name.substringAfterLast('/').equals("manifest.xml", ignoreCase = true)) {
                        "MANIFEST/manifest.xml"
                    } else e.name
                    out.putNextEntry(java.util.zip.ZipEntry(name))
                    out.write(bytes)
                    out.closeEntry()
                }
            }
        }
    }
}
