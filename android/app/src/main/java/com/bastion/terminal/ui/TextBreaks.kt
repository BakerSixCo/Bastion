package com.bastion.terminal.ui

/**
 * Display-only wrapping help for file-style names ("USDA-Complete-Guide-to-Home-Canning-2015"). Unicode line breaking
 * forbids a break after "-" before a digit, so at large font sizes such names were split mid-word (FontScaleUiTest,
 * 12-01). A zero-width space after each separator gives the line breaker a place to wrap; nothing visible changes.
 * Never used on numbers, sizes or text that is copied or sent.
 */
object TextBreaks {
    const val ZWSP = '​'
    private val SEPARATORS = setOf('-', '_', '.', '/')

    fun soft(name: String): String = buildString(name.length + 8) {
        for (c in name) {
            append(c)
            if (c in SEPARATORS) append(ZWSP)
        }
    }
}
