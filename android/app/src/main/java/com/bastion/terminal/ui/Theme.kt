package com.bastion.terminal.ui

import android.app.Activity
import android.content.Context
import android.os.Build
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material3.ColorScheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.ReadOnlyComposable
import androidx.compose.runtime.SideEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.toArgb
import androidx.compose.ui.platform.LocalView
import androidx.core.view.WindowCompat
import kotlinx.coroutines.flow.MutableStateFlow

/**
 * Night: dark, for use after dark and to save the screen's light. Every Material 3 colour role is set. Roles left out
 * fall back to Material's purple baseline, which is how cards, the navigation bar and tonal buttons came to be
 * purple-grey in a green theme. Body text roles keep at least 7:1 against every surface they sit on (WCAG AAA), and
 * accent text at least 4.5:1 (AA); ThemeContrastTest checks both schemes.
 */
internal val DarkColors = darkColorScheme(
    primary = Color(0xFF8BC34A),
    onPrimary = Color(0xFF0B1008),
    primaryContainer = Color(0xFF2F4A14),
    onPrimaryContainer = Color(0xFFD9EFB8),
    inversePrimary = Color(0xFF3F6A12),
    secondary = Color(0xFFB0BEC5),
    onSecondary = Color(0xFF101413),
    secondaryContainer = Color(0xFF3B4F26),
    onSecondaryContainer = Color(0xFFDDEBC8),
    tertiary = Color(0xFFA7C8D8),
    onTertiary = Color(0xFF0E1A20),
    tertiaryContainer = Color(0xFF27404C),
    onTertiaryContainer = Color(0xFFD3E6F0),
    background = Color(0xFF0E120F),
    onBackground = Color(0xFFE6ECE6),
    surface = Color(0xFF171C18),
    onSurface = Color(0xFFE6ECE6),
    surfaceVariant = Color(0xFF232A24),
    onSurfaceVariant = Color(0xFFC3CCC3),
    surfaceTint = Color(0xFF8BC34A),
    inverseSurface = Color(0xFFE6ECE6),
    inverseOnSurface = Color(0xFF232A24),
    surfaceDim = Color(0xFF0E120F),
    surfaceBright = Color(0xFF343C35),
    surfaceContainerLowest = Color(0xFF0A0D0B),
    surfaceContainerLow = Color(0xFF141915),
    surfaceContainer = Color(0xFF1A201B),
    surfaceContainerHigh = Color(0xFF212722),
    surfaceContainerHighest = Color(0xFF2A312B),
    outline = Color(0xFF8D978D),
    outlineVariant = Color(0xFF424A43),
    error = Color(0xFFFFB74D),
    onError = Color(0xFF201303),
    errorContainer = Color(0xFF5A3A00),
    onErrorContainer = Color(0xFFFFDDB0),
)

/**
 * Day: light, for reading in sunlight, where a dark screen washes out. The same greens and ambers as the night scheme,
 * darkened until text keeps 7:1 on every surface (WCAG AAA), as the night scheme does.
 */
internal val LightColors = lightColorScheme(
    primary = Color(0xFF264D08),
    onPrimary = Color(0xFFFFFFFF),
    primaryContainer = Color(0xFFCBEBA4),
    onPrimaryContainer = Color(0xFF0F2000),
    inversePrimary = Color(0xFF9CCC65),
    secondary = Color(0xFF465259),
    onSecondary = Color(0xFFFFFFFF),
    secondaryContainer = Color(0xFFD7E6C6),
    onSecondaryContainer = Color(0xFF141F0C),
    tertiary = Color(0xFF1F4F62),
    onTertiary = Color(0xFFFFFFFF),
    tertiaryContainer = Color(0xFFC6E5F3),
    onTertiaryContainer = Color(0xFF00202B),
    background = Color(0xFFF7F9F2),
    onBackground = Color(0xFF191C17),
    surface = Color(0xFFF7F9F2),
    onSurface = Color(0xFF191C17),
    surfaceVariant = Color(0xFFDFE4D7),
    onSurfaceVariant = Color(0xFF3A4134),
    surfaceTint = Color(0xFF264D08),
    inverseSurface = Color(0xFF2E312B),
    inverseOnSurface = Color(0xFFF0F2EA),
    surfaceDim = Color(0xFFD8DBD2),
    surfaceBright = Color(0xFFF7F9F2),
    surfaceContainerLowest = Color(0xFFFFFFFF),
    surfaceContainerLow = Color(0xFFF1F4EB),
    surfaceContainer = Color(0xFFEBEEE5),
    surfaceContainerHigh = Color(0xFFE5E9DF),
    surfaceContainerHighest = Color(0xFFE0E4DA),
    outline = Color(0xFF646C5D),
    outlineVariant = Color(0xFFC2C8B8),
    error = Color(0xFF6E3A00),
    onError = Color(0xFFFFFFFF),
    errorContainer = Color(0xFFFFDDB8),
    onErrorContainer = Color(0xFF2B1500),
)

/**
 * Day or night colours (Settings → Screen). [Mode.PHONE], the default, follows Android's dark theme setting, which
 * can switch at sunset (Material 3 / Android guidance: respect the system setting, let the user override it).
 */
object ThemeChoice {
    enum class Mode(val label: String) { PHONE("Same as phone"), LIGHT("Light"), DARK("Dark") }

    val mode = MutableStateFlow(Mode.PHONE)

    private fun prefs(c: Context) = c.getSharedPreferences("device", Context.MODE_PRIVATE)

    /** Called before the first frame, so BASTION never opens in one scheme and then switches. */
    fun load(c: Context) {
        mode.value = Mode.entries.firstOrNull { it.name == prefs(c).getString("theme", null) } ?: Mode.PHONE
    }

    fun set(c: Context, m: Mode) {
        prefs(c).edit().putString("theme", m.name).apply()
        mode.value = m
    }
}

/** The colours BASTION uses for [mode], given whether Android is in dark theme. */
internal fun colorsFor(mode: ThemeChoice.Mode, systemDark: Boolean): ColorScheme = when (mode) {
    ThemeChoice.Mode.LIGHT -> LightColors
    ThemeChoice.Mode.DARK -> DarkColors
    ThemeChoice.Mode.PHONE -> if (systemDark) DarkColors else LightColors
}

/** Search-hit highlight in snippets and the reader: the theme's primary green, bold where it is used. */
val HighlightColor: Color
    @Composable @ReadOnlyComposable get() = MaterialTheme.colorScheme.primary

@Composable
fun BastionTheme(content: @Composable () -> Unit) {
    val mode by ThemeChoice.mode.collectAsState()
    val colors = colorsFor(mode, isSystemInDarkTheme())
    val dark = colors === DarkColors
    val view = LocalView.current
    if (!view.isInEditMode) {
        SideEffect {
            val window = (view.context as? Activity)?.window ?: return@SideEffect
            // Dark status and navigation bar icons on the light scheme, light icons on the dark one.
            WindowCompat.getInsetsController(window, view).apply {
                isAppearanceLightStatusBars = !dark
                isAppearanceLightNavigationBars = !dark
            }
            // No system scrim behind 3-button navigation: every screen keeps its content clear of the bar (Scaffold
            // insets, safeDrawingPadding), so the bar shows BASTION's own background. With the scrim on, the S24+ drew
            // a dark band under the light scheme (12-01). Android's edge-to-edge guidance for apps that pad their content.
            window.isNavigationBarContrastEnforced = false
            // Before Android 15 the bars are not drawn behind the app: give them the app's background.
            if (Build.VERSION.SDK_INT < Build.VERSION_CODES.VANILLA_ICE_CREAM) {
                @Suppress("DEPRECATION")
                window.statusBarColor = colors.background.toArgb()
                @Suppress("DEPRECATION")
                window.navigationBarColor = colors.background.toArgb()
            }
        }
    }
    MaterialTheme(colorScheme = colors, content = content)
}
