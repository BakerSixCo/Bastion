package com.bastion.terminal.ui

import androidx.compose.material3.ColorScheme
import androidx.compose.ui.graphics.Color
import org.junit.Assert.assertSame
import org.junit.Assert.assertTrue
import org.junit.Test
import kotlin.math.pow

/**
 * Both colour schemes stay readable (WCAG 2.2 contrast): body text 7:1 on every surface it sits on (AAA, for
 * sunlight), accent text 4.5:1 (AA), borders 3:1 (1.4.11). Material's baseline purple must never show through.
 */
class ThemeContrastTest {
    private fun lum(c: Color): Double {
        fun ch(v: Float) = if (v <= 0.04045f) v / 12.92 else ((v + 0.055) / 1.055).pow(2.4)
        return 0.2126 * ch(c.red) + 0.7152 * ch(c.green) + 0.0722 * ch(c.blue)
    }

    private fun ratio(a: Color, b: Color): Double {
        val (x, y) = lum(a) to lum(b)
        return (maxOf(x, y) + 0.05) / (minOf(x, y) + 0.05)
    }

    private fun check(name: String, s: ColorScheme) {
        val surfaces = mapOf(
            "background" to s.background, "surface" to s.surface, "surfaceContainer" to s.surfaceContainer,
            "surfaceContainerHigh" to s.surfaceContainerHigh, "surfaceContainerHighest" to s.surfaceContainerHighest,
        )
        val bad = ArrayList<String>()
        fun need(what: String, fg: Color, bg: Color, min: Double) {
            val r = ratio(fg, bg)
            if (r < min) bad += "$what ${"%.2f".format(r)} < $min"
        }
        for ((sn, bg) in surfaces) {
            need("onSurface/$sn", s.onSurface, bg, 7.0)
            need("onSurfaceVariant/$sn", s.onSurfaceVariant, bg, 7.0)
            need("primary/$sn", s.primary, bg, 4.5)
            need("error/$sn", s.error, bg, 4.5)
            need("outline/$sn", s.outline, bg, 3.0)
        }
        need("onBackground/background", s.onBackground, s.background, 7.0)
        need("onPrimary/primary", s.onPrimary, s.primary, 7.0)
        need("onPrimaryContainer", s.onPrimaryContainer, s.primaryContainer, 7.0)
        need("onSecondaryContainer", s.onSecondaryContainer, s.secondaryContainer, 7.0)
        need("onTertiaryContainer", s.onTertiaryContainer, s.tertiaryContainer, 7.0)
        need("onError/error", s.onError, s.error, 7.0)
        need("onErrorContainer", s.onErrorContainer, s.errorContainer, 7.0)
        // Snackbars: text and the Undo action on the inverse surface.
        need("inverseOnSurface", s.inverseOnSurface, s.inverseSurface, 7.0)
        need("inversePrimary/inverseSurface", s.inversePrimary, s.inverseSurface, 4.5)
        assertTrue("$name: ${bad.joinToString("; ")}", bad.isEmpty())
    }

    @Test
    fun darkSchemeIsReadable() = check("dark", DarkColors)

    @Test
    fun lightSchemeIsReadable() = check("light", LightColors)

    @Test
    fun choiceFollowsThePhoneUnlessSet() {
        assertSame(DarkColors, colorsFor(ThemeChoice.Mode.PHONE, systemDark = true))
        assertSame(LightColors, colorsFor(ThemeChoice.Mode.PHONE, systemDark = false))
        assertSame(LightColors, colorsFor(ThemeChoice.Mode.LIGHT, systemDark = true))
        assertSame(DarkColors, colorsFor(ThemeChoice.Mode.DARK, systemDark = false))
    }

    /** Material 3's baseline purple (#6750A4 light, #D0BCFF dark) means a role was left unset. */
    @Test
    fun noBaselinePurple() {
        val purple = setOf(Color(0xFF6750A4), Color(0xFFD0BCFF), Color(0xFF625B71), Color(0xFFCCC2DC), Color(0xFFE8DEF8), Color(0xFF4A4458))
        for ((name, s) in listOf("dark" to DarkColors, "light" to LightColors)) {
            val roles = listOf(s.primary, s.secondary, s.tertiary, s.primaryContainer, s.secondaryContainer, s.tertiaryContainer,
                s.surfaceTint, s.inversePrimary, s.surfaceContainer, s.surfaceContainerHighest, s.outline)
            assertTrue("$name uses a baseline purple role", roles.none { it in purple })
        }
    }
}
