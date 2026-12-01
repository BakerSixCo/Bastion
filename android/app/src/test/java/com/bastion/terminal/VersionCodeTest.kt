package com.bastion.terminal

import org.junit.Assert.assertTrue
import org.junit.Test

/** Gap plan 5h: the version code comes from the commit time, so every update installs over the build before it. */
class VersionCodeTest {
    @Test
    fun versionCodeComesFromTheCommitTime() {
        // 2026-12-01 is about 29.9 million minutes after 1970; 1 means git was missing when the app was built.
        assertTrue("versionCode ${BuildConfig.VERSION_CODE} is not a commit time", BuildConfig.VERSION_CODE > 29_000_000)
    }
}
