package com.bastion.terminal.ui

import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color

/**
 * Dark-first, high-contrast theme: the station is read outdoors and at night.
 *
 * Every Material 3 colour role is set. Roles left out fall back to Material's purple baseline, which is how cards,
 * the navigation bar and tonal buttons came to be purple-grey in a green theme. Text roles keep at least 7:1 against
 * the surface they sit on (WCAG AAA), for sunlight.
 */
private val DarkColors = darkColorScheme(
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

val HighlightColor = Color(0xFF9CCC65)

@Composable
fun BastionTheme(content: @Composable () -> Unit) {
    MaterialTheme(colorScheme = DarkColors, content = content)
}
