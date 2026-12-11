package com.bastion.terminal.ui

import androidx.activity.compose.BackHandler
import android.content.res.Configuration
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.consumeWindowInsets
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.SnackbarDuration
import androidx.compose.material3.SnackbarHost
import androidx.compose.material3.SnackbarResult
import androidx.compose.material3.SnackbarHostState
import androidx.compose.runtime.rememberCoroutineScope
import kotlinx.coroutines.launch
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.safeDrawingPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.NavigationRail
import androidx.compose.material3.NavigationRailItem
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Home
import androidx.compose.material.icons.automirrored.filled.List
import androidx.compose.material.icons.filled.Settings
import androidx.compose.material3.IconButton
import androidx.compose.material3.TopAppBar
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.NavigationBar
import androidx.compose.material3.NavigationBarItem
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.unit.Density
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableLongStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.saveable.rememberSaveableStateHolder
import androidx.compose.runtime.setValue
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import com.bastion.terminal.kiwix.ZimLibrary
import com.bastion.terminal.security.AppLock

/** [ASK] is the Guides tab (owner 12-07 "Proceed"); its name is kept so saved tab states stay valid. */
private enum class Tab { HOME, ASK, MAP, MESH, LIBRARY }

/**
 * The device's Home button was pressed while BASTION is the home screen (MainActivity.onNewIntent). Like any
 * launcher, BASTION then shows Home: Settings, readers and the emergency screen close (a running guide keeps its step).
 */
object HomePress {
    val count = kotlinx.coroutines.flow.MutableStateFlow(0)
}

@Composable
fun BastionApp() {
    val ctx = LocalContext.current
    remember(ctx) { AppLock.needsPin(ctx) }
    val sessionOpen by AppLock.sessionOpen.collectAsState()
    val screens = rememberSaveableStateHolder()
    // Turn-by-turn keeps the screen on even when the app PIN screen is showing.
    val routeSession = remember { RouteSession.get(ctx) }
    val rootView = androidx.compose.ui.platform.LocalView.current
    androidx.compose.runtime.DisposableEffect(routeSession.navigating) {
        rootView.keepScreenOn = routeSession.navigating
        onDispose { rootView.keepScreenOn = false }
    }
    // Directions on screen hold off the idle lock (not the lock on leaving BASTION).
    val trail by remember { com.bastion.terminal.nav.TrailSession.get(ctx) }.state.collectAsState()
    val guiding = routeSession.navigating || trail.mode == com.bastion.terminal.nav.TrailSession.Mode.RETRACING
    androidx.compose.runtime.DisposableEffect(guiding) {
        AppLock.setGuiding(guiding)
        onDispose { AppLock.setGuiding(false) }
    }

    // Restore the library and keep the mesh running even before the user unlocks.
    LaunchedEffect(Unit) {
        ZimLibrary.get(ctx).restore()
        com.bastion.terminal.data.LibraryStore.get(ctx).importKit(ZimLibrary.get(ctx))
    }
    if (com.bastion.terminal.ai.AiAnswerPolicy.chatModelAllowed) LaunchedEffect(Unit) { com.bastion.terminal.ai.LocalAi.get(ctx).checkKit() }
    LaunchedEffect(Unit) { com.bastion.terminal.BastionService.sync(ctx) }
    LaunchedEffect(Unit) { com.bastion.terminal.mesh.MeshInbox.reconnect(ctx) }

    if (!sessionOpen && AppLock.hasAppPin(ctx)) {
        Surface(color = MaterialTheme.colorScheme.background) { LockScreen() }
    } else {
        // An external picker can return while the PIN screen is up. Its launcher key survives
        // the lock and the activity result is delivered when the original screen is composed again.
        screens.SaveableStateProvider("unlocked") { BastionContent() }
    }
}

@OptIn(androidx.compose.material3.ExperimentalMaterial3Api::class)
@Composable
private fun BastionContent() {
    var tab by rememberSaveable { mutableStateOf(Tab.HOME) }
    // Each tab keeps its own saved state (map view, scroll, typed text) while another tab, Settings or a reader is
    // open, like Navigation's back stack (screen tour 12-01: reopening Map jumped back to the phone mid-route).
    // Declared before the early returns below so the saved states outlive those screens.
    val tabStates = rememberSaveableStateHolder()
    var readerDocId by rememberSaveable { mutableLongStateOf(-1L) }
    var readerQuery by rememberSaveable { mutableStateOf("") }
    var readerZimPath by rememberSaveable { mutableStateOf<String?>(null) }
    var readerZimFile by rememberSaveable { mutableStateOf("") }
    var emergency by rememberSaveable { mutableStateOf(false) }
    var settings by rememberSaveable { mutableStateOf(false) }
    var trail by rememberSaveable { mutableStateOf(false) }
    // Library passage search, opened over Guides (from Guides, or from Home and Mesh with a query).
    var librarySearch by rememberSaveable { mutableStateOf(false) }
    // A Guides topic to open, from an emergency tile on the EMERGENCY screen ("" = the index); Guides clears it once open.
    var guideTopic by rememberSaveable { mutableStateOf<String?>(null) }
    val presses by HomePress.count.collectAsState()
    var handledPress by rememberSaveable { mutableIntStateOf(HomePress.count.value) }
    LaunchedEffect(presses) {
        if (presses != handledPress) {
            handledPress = presses
            tab = Tab.HOME; settings = false; emergency = false; readerDocId = -1L; readerZimPath = null
        }
    }

    val ctx = LocalContext.current
    var needsDisclaimer by androidx.compose.runtime.remember { mutableStateOf(Disclaimer.required(ctx)) }
    if (needsDisclaimer) {
        DisclaimerGate(onAccepted = { needsDisclaimer = false })
        return
    }

    // Opening Mesh counts its messages as seen (Home shows how many came in since).
    val meshChanges by androidx.compose.runtime.remember { com.bastion.terminal.mesh.MeshInbox.get(ctx) }.changes.collectAsState()
    LaunchedEffect(tab, meshChanges) { if (tab == Tab.MESH) com.bastion.terminal.mesh.MeshInbox.get(ctx).markSeen() }

    if (emergency) {
        // Clear of the status and gesture bars (Android 15 draws apps edge to edge), so the TEST banner and
        // the bottom buttons are never under them.
        Surface(Modifier.fillMaxSize(), color = MaterialTheme.colorScheme.background) {
            androidx.compose.foundation.layout.Box(Modifier.safeDrawingPadding()) {
                EmergencyScreen(
                    onClose = { emergency = false },
                    // A tile opens its topic in Guides ("" opens the Guides index).
                    onGuideTopic = { name -> guideTopic = name; emergency = false; librarySearch = false; tab = Tab.ASK },
                )
            }
        }
        return
    }

    readerZimPath?.let { path ->
        BackHandler { readerZimPath = null }
        Surface(color = MaterialTheme.colorScheme.background) {
            ZimReaderScreen(zimFile = readerZimFile, path = path, query = readerQuery, onClose = { readerZimPath = null })
        }
        return
    }

    if (readerDocId >= 0) {
        BackHandler { readerDocId = -1L }
        // The reader sits outside the Scaffold, so it needs its own Surface to
        // supply the theme's content color; without one, text falls back to
        // black on the dark window background (found on emulator 2026-11-21).
        Surface(color = MaterialTheme.colorScheme.background) {
            ReaderScreen(
                docId = readerDocId,
                query = readerQuery,
                onClose = { readerDocId = -1L },
            )
        }
        return
    }

    if (settings) {
        Surface(Modifier.fillMaxSize(), color = MaterialTheme.colorScheme.background) { SettingsScreen(onClose = { settings = false }) }
        return
    }

    if (trail) {
        BackHandler { trail = false }
        Surface(Modifier.fillMaxSize(), color = MaterialTheme.colorScheme.background) {
            androidx.compose.foundation.layout.Box(Modifier.safeDrawingPadding()) { TrailScreen(onClose = { trail = false }) }
        }
        return
    }

    val open: (Long, String) -> Unit = { id, q ->
        readerDocId = id
        readerQuery = q
    }

    val items = listOf(
        Triple(Tab.HOME, "Home", Icons.Filled.Home),
        Triple(Tab.ASK, "Guides", Icons.AutoMirrored.Filled.List),
        Triple(Tab.MAP, "Map", BastionIcons.Map),
        Triple(Tab.MESH, "Mesh", BastionIcons.Forum),
        Triple(Tab.LIBRARY, "Library", BastionIcons.Book),
    )
    // Sideways there is little height to spare, so the tabs move to the left edge.
    val sideways = LocalConfiguration.current.orientation == Configuration.ORIENTATION_LANDSCAPE

    // BASTION's settings: the gear at the top right of every top-level screen (Material 3 top app bar action;
    // owner 11-30). Sideways the bar would take too much height, so the gear heads the navigation rail instead.
    val gear: @Composable () -> Unit = {
        IconButton(onClick = { settings = true }) { Icon(Icons.Filled.Settings, contentDescription = "Settings") }
    }
    val title = items.first { it.first == tab }.second.let { if (tab == Tab.HOME) "BASTION" else it }
    // Back from another top-level screen returns to Home, the start destination (Android navigation principles);
    // a screen's own back handlers, composed later, still come first. On Home, Back does nothing, like a launcher.
    BackHandler(enabled = tab != Tab.HOME) { tab = Tab.HOME }
    // Short confirmations ("Removed X.") are Material snackbars: brief, announced by TalkBack, never left on screen.
    val snackbar = androidx.compose.runtime.remember { SnackbarHostState() }
    val scope = rememberCoroutineScope()
    val say: (String) -> Unit = { text ->
        scope.launch { snackbar.currentSnackbarData?.dismiss(); snackbar.showSnackbar(text) }
    }
    // With Undo: shown long (an action needs time to reach; SnackbarHost also stretches it for accessibility settings).
    val sayUndoable: (String, () -> Unit) -> Unit = { text, undo ->
        scope.launch {
            snackbar.currentSnackbarData?.dismiss()
            if (snackbar.showSnackbar(text, actionLabel = "Undo", duration = SnackbarDuration.Long) == SnackbarResult.ActionPerformed) undo()
        }
    }
    Scaffold(
        snackbarHost = { SnackbarHost(snackbar) },
        // The title is the screen's heading, so a screen reader can jump to it.
        topBar = { if (!sideways) TopAppBar(title = { Text(title, Modifier.semantics { heading() }) }, actions = { gear() }) },
        bottomBar = {
            if (!sideways) NavigationBar {
                items.forEach { (t, name, icon) ->
                    NavigationBarItem(
                        selected = tab == t,
                        onClick = { tab = t },
                        icon = { Icon(icon, contentDescription = null) },   // the label names it
                        label = { NavLabel(name) },
                    )
                }
            }
        }
    ) { pad ->
        // The bars' space is marked as used, so a screen's imePadding adds only the keyboard above them.
        Row(Modifier.padding(pad).consumeWindowInsets(pad)) {
            if (sideways) NavigationRail(header = { gear() }) {
                // Scrolls: five destinations do not fit a short screen at large font sizes, and none may be cut off.
                Column(Modifier.verticalScroll(rememberScrollState())) {
                    items.forEach { (t, name, icon) ->
                        NavigationRailItem(
                            selected = tab == t,
                            onClick = { tab = t },
                            icon = { Icon(icon, contentDescription = null) },   // the label names it
                            label = { NavLabel(name) },
                        )
                    }
                }
            }
            val page = Modifier.weight(1f).fillMaxHeight()
            tabStates.SaveableStateProvider(tab.name) { when (tab) {
                Tab.HOME -> HomeScreen(
                    page,
                    onEmergency = { emergency = true },
                    onOpenMap = { tab = Tab.MAP },
                    onOpenMesh = { tab = Tab.MESH },
                    onOpenTrail = { trail = true },
                    onMessage = say,
                    onUndoable = sayUndoable,
                    // A typed question goes to the library passage search (Guides never answers questions).
                    onAsk = { q ->
                        com.bastion.terminal.ai.AskSession.get(ctx).let { it.query = q; it.search() }
                        librarySearch = true
                        tab = Tab.ASK
                    },
                )
                Tab.ASK -> GuidesScreen(
                    page,
                    library = librarySearch,
                    onLibrary = { librarySearch = it },
                    onOpen = open,
                    onOpenZim = { file, path, q ->
                        readerZimFile = file
                        readerZimPath = path
                        readerQuery = q
                    },
                    openTopic = guideTopic,
                    onTopicOpened = { guideTopic = null },
                )
                Tab.MAP -> MapScreen(page)
                Tab.MESH -> MeshScreen(
                    page,
                    // A received message is searched in the library as data, never taken as an instruction.
                    onAsk = { text ->
                        com.bastion.terminal.ai.AskSession.get(ctx).let { it.query = text; it.search() }
                        librarySearch = true
                        tab = Tab.ASK
                    },
                )
                Tab.LIBRARY -> LibraryScreen(page, onOpen = open)
            } }
        }
    }
}

/**
 * A navigation label: one line, its growth capped at 150% of normal. The bar's items have a fixed width, so at 200%
 * "Library" broke into "Librar|y" (FontScaleUiTest, 12-01). The icon beside it still names the tab; text elsewhere
 * scales fully.
 */
@Composable
private fun NavLabel(name: String) {
    val d = LocalDensity.current
    CompositionLocalProvider(LocalDensity provides Density(d.density, d.fontScale.coerceAtMost(1.5f))) {
        Text(name, maxLines = 1, softWrap = false)
    }
}
