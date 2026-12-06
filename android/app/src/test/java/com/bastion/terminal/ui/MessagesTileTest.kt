package com.bastion.terminal.ui

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

/** The Messages tile opens one named app, never Android's chooser, which kiosk mode blocks (S24+ 12-05). */
class MessagesTileTest {
    private val google = "com.google.android.apps.messaging"
    private val samsung = "com.samsung.android.messaging"

    @Test fun theSmsRoleHolderWinsWhenTwoAppsCanText() {
        // The S24+ on 12-05: two messaging apps, Google Messages holds the SMS role.
        assertEquals(google, messagesPackage(google, listOf(google, samsung)))
    }

    @Test fun withNoDefaultTheOnlyMessagingAppIsUsed() {
        assertEquals(samsung, messagesPackage(null, listOf(samsung)))
        assertEquals(samsung, messagesPackage("", listOf(samsung, samsung)))
    }

    @Test fun twoAppsAndNoDefaultLeaveTheChoiceToAndroid() {
        assertNull(messagesPackage(null, listOf(google, samsung)))
        assertNull(messagesPackage(null, emptyList()))
    }
}
