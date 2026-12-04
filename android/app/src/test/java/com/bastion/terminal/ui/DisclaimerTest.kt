package com.bastion.terminal.ui

import com.bastion.terminal.security.AppLock
import org.junit.Assert.*
import org.junit.Test
import java.io.File
import javax.xml.parsers.DocumentBuilderFactory

class DisclaimerTest {
    @Test fun versionGateAndWipePolicy() {
        assertTrue(Disclaimer.required(0, 1))
        assertTrue(Disclaimer.required(1, 2))
        assertFalse(Disclaimer.required(1, 1))
        assertFalse(Disclaimer.required(2, 1))
        assertFalse(Disclaimer.PREFS in AppLock.KEEP_PREFS)
    }

    @Test fun resourceTextMatchesFrozenOwnerText() {
        val resource = sequenceOf(File("src/main/res/values/disclaimer.xml"),
            File("app/src/main/res/values/disclaimer.xml")).first { it.exists() }
        val strings = DocumentBuilderFactory.newInstance().newDocumentBuilder().parse(resource)
            .getElementsByTagName("string")
        val text = (0 until strings.length).associate { i ->
            val node = strings.item(i)
            node.attributes.getNamedItem("name").nodeValue to node.textContent
                .replace(92.toChar().toString() + "n", "\n")
                .replace(92.toChar().toString() + '"', "\"")
                .replace(92.toChar().toString() + "'", "'")
        }
        val fixture = checkNotNull(javaClass.getResource("/disclaimer-v1.txt")).readText()
            .replace("\r\n", "\n") // a Windows checkout has CRLF line endings; the owner's text uses "\n"
        assertEquals(fixture, text.getValue("disclaimer_short") + "\n\n" + text.getValue("disclaimer_terms"))
        assertEquals("0869b572f735902a3f080b308b3bb40ad1615d91566f994ce5d624f00688b874", Disclaimer.hash(fixture))
    }
}
