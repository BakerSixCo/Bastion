package com.bastion.terminal.link

import android.content.Intent
import android.content.pm.PackageManager
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import kotlinx.coroutines.runBlocking
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertTrue
import org.junit.Assume.assumeTrue
import org.junit.Test
import org.junit.runner.RunWith

/**
 * "Send to ATAK" resolves to ATAK's own import screen with a read-only content URI from BASTION's FileProvider, on a
 * device where ATAK is installed and a TAK package was imported (skipped otherwise). Does not start ATAK.
 */
@RunWith(AndroidJUnit4::class)
class SendToAtakDeviceTest {
    private val ctx = InstrumentationRegistry.getInstrumentation().targetContext

    @Test
    fun resolvesToAtakImportWithAPrivateUri() = runBlocking {
        val link = LinkClient.get(ctx)
        assumeTrue("ATAK installed", ctx.packageManager.getLaunchIntentForPackage(LinkClient.ATAK) != null)
        assumeTrue("TAK package imported", link.canExportForAtak())
        val i = link.sendToAtakIntent()
        assertNotNull(i)
        val uri = androidx.core.content.IntentCompat.getParcelableExtra(i!!, Intent.EXTRA_STREAM, android.net.Uri::class.java)!!
        assertEquals("content", uri.scheme)
        assertEquals(ctx.packageName + ".files", uri.authority)
        assertTrue(i.flags and Intent.FLAG_GRANT_READ_URI_PERMISSION != 0)
        val target = ctx.packageManager.resolveActivity(i, PackageManager.MATCH_DEFAULT_ONLY)
        assertNotNull("ATAK accepts the share", target)
        assertEquals(LinkClient.ATAK, target!!.activityInfo.packageName)
        // The copy ATAK reads has the manifest where ATAK looks for it.
        val zip = java.util.zip.ZipInputStream(ctx.contentResolver.openInputStream(uri)!!)
        val entries = generateSequence { zip.nextEntry?.name }.toList()
        zip.close()
        assertTrue(entries.toString(), "MANIFEST/manifest.xml" in entries)
    }
}
