package com.bastion.terminal.ui

import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

/**
 * Fixes from the 12-01 screen tour that live in screen wiring (their behaviour is checked on a phone; this keeps the
 * wiring from being lost). The cloudy-water row has a Compose UI test (`CalcUiTest`).
 */
class ScreenTourFixesTest {
    private val ui = sequenceOf(File("src/main"), File("app/src/main")).first { it.isDirectory }
        .resolve("java/com/bastion/terminal/ui")

    @Test
    fun eachTabKeepsItsStateWhileAwayIncludingBehindOverlays() {
        val app = ui.resolve("BastionApp.kt").readText()
        assertTrue("one saveable state per tab", "tabStates.SaveableStateProvider(tab.name)" in app)
        val holder = app.indexOf("val tabStates = rememberSaveableStateHolder()")
        assertTrue("holder declared", holder > 0)
        for (overlay in listOf("if (emergency)", "readerZimPath?.let", "if (settings)")) {
            assertTrue("holder outlives $overlay", holder < app.indexOf(overlay))
        }
        val lock = app.indexOf("if (!sessionOpen && AppLock.hasAppPin(ctx))")
        val screens = app.indexOf("val screens = rememberSaveableStateHolder()")
        assertTrue("the screen state holder survives locking", screens in 0 until lock)
        assertTrue("the PIN gate saves the unlocked screens together",
            "screens.SaveableStateProvider(\"unlocked\") { BastionContent() }" in app)
    }

    @Test
    fun aNewSearchStartsAtTheTopEvenThoughAskKeepsItsScroll() {
        val ask = ui.resolve("AskScreen.kt").readText()
        assertTrue("LaunchedEffect(s.searchNo)" in ask && "list.scrollToItem(0)" in ask && "state = list," in ask)
    }

    @Test
    fun releaseAskNeverPromisesAnAiAnswer() {
        // Found by the release smoke 12-01: release Ask still said "these exact passages are what the local AI may use".
        val ask = ui.resolve("AskScreen.kt").readText()
        assertTrue("intro", "if (!com.bastion.terminal.ai.AiAnswerPolicy.generationAllowed) RELEASE_ASK_INTRO" in ask)
        assertTrue("sources header", "if (com.bastion.terminal.ai.AiAnswerPolicy.generationAllowed) \"Sources" in ask)
        assertTrue("no promise in release text", "AI" !in RELEASE_ASK_INTRO)
    }

    @Test
    fun askOpensWithOneShortWarning() {
        // Owner 12-03: the intro and the reference list took half the screen. One line: confirm with a doctor or
        // specialist, otherwise the original source. A working reference adds nothing; a broken one is still shown.
        assertTrue("doctor" in RELEASE_ASK_INTRO && "original source" in RELEASE_ASK_INTRO)
        assertTrue("one short line", RELEASE_ASK_INTRO.length <= 100 && "\n" !in RELEASE_ASK_INTRO)
        val ask = ui.resolve("AskScreen.kt").readText()
        assertTrue("a ready reference says nothing", "is ZimState.Ready -> null" in ask)
        assertTrue("no reference list", "Not used for answers" !in ask && "searched too" !in ask)
        assertTrue("a missing reference is still said", "is ZimState.NoZim ->" in ask && "is ZimState.Failed ->" in ask)
    }

    @Test
    fun backClosesRouteStepsBeforeLeavingMap() {
        val map = ui.resolve("MapScreen.kt").readText()
        assertTrue("BackHandler(enabled = showLegs) { showLegs = false }" in map)
        assertTrue("steps survive a tab switch", "var showLegs by rememberSaveable" in map)
        assertTrue("the view survives a tab switch", "var cx by rememberSaveable" in map && "var zoom by rememberSaveable" in map)
    }
}
