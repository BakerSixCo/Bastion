package com.bastion.terminal.map

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

class PackLabelTest {
    @Test
    fun statePacksReadAsStateNames() {
        assertEquals("Idaho state map", PackLabel.of("state-id"))
        assertEquals("Montana state map", PackLabel.of("STATE-MT"))
        assertEquals("Idaho state map (roads only (test))", PackLabel.of("state-id roads only (test)"))
    }

    @Test
    fun otherNamesAreShownAsTheyAre() {
        assertEquals("Sawtooths", PackLabel.of("Sawtooths"))
        assertEquals("unknown code stays", "state-zz", PackLabel.of("state-zz"))
        assertEquals("statehouse", PackLabel.of("statehouse"))
    }

    @Test
    fun theMapScreenShowsLabelsNotRawNames() {
        val src = sequenceOf(File("src/main"), File("app/src/main")).first { it.isDirectory }
        val map = src.resolve("java/com/bastion/terminal/ui/MapScreen.kt").readText()
        assertTrue("route card", "route.packsUsed.joinToString(\", \") { PackLabel.of(it) }" in map)
        assertTrue("Layers list", "\${PackLabel.of(p.name)} — detail" in map)
    }
}
