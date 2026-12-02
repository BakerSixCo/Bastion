package com.bastion.terminal.ui

import org.junit.Assert.assertEquals
import org.junit.Test

class TextBreaksTest {
    @Test
    fun breakPointsAfterSeparatorsOnly() {
        val z = TextBreaks.ZWSP
        assertEquals("army-${z}tm-${z}3-${z}34", TextBreaks.soft("army-tm-3-34"))
        assertEquals("a_${z}b.${z}pdf", TextBreaks.soft("a_b.pdf"))
        assertEquals("no separators stay as they are", "Slaughtering", TextBreaks.soft("Slaughtering"))
        assertEquals("what shows is unchanged", "USDA-Guide-2015", TextBreaks.soft("USDA-Guide-2015").replace(z.toString(), ""))
    }
}
