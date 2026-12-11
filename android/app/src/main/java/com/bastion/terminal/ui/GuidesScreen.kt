package com.bastion.terminal.ui

import androidx.activity.compose.BackHandler
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.IntrinsicSize
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.imePadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.LazyListScope
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.text.selection.SelectionContainer
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Clear
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Card
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.produceState
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.listSaver
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.saveable.rememberSaveableStateHolder
import androidx.compose.runtime.setValue
import androidx.compose.runtime.snapshots.SnapshotStateList
import androidx.compose.runtime.toMutableStateList
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalSoftwareKeyboardController
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import com.bastion.terminal.ai.AskSession
import com.bastion.terminal.guide.GuideFilter
import com.bastion.terminal.guide.GuideMeaning
import com.bastion.terminal.guide.GuidePage
import com.bastion.terminal.guide.GuideRow
import com.bastion.terminal.guide.GuideStore
import com.bastion.terminal.guide.GuideText
import com.bastion.terminal.guide.GuideTopic
import com.bastion.terminal.guide.Guides
import com.bastion.terminal.speech.PushToTalk
import com.bastion.terminal.speech.SpeechText
import java.time.LocalDate
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.withContext

/** What the Guides screen shows while it reads its pages. */
private sealed interface GuideLoad {
    data object Loading : GuideLoad
    data class Ready(val guides: Guides) : GuideLoad
    data object Failed : GuideLoad
}

/** A screen opened from the guide index, kept as text so the back stack survives tab switches and process death. */
private sealed interface GuideStep {
    data class Topic(val name: String) : GuideStep
    data class Page(val id: String, val terms: List<String>) : GuideStep
}

private const val STEP_SEP = ''

private fun GuideStep.code(): String = when (this) {
    is GuideStep.Topic -> "t$STEP_SEP$name"
    is GuideStep.Page -> "p$STEP_SEP$id$STEP_SEP" + terms.joinToString(" ")
}

/** A topic with one page opens that page; otherwise its list of pages. */
private fun guideOpen(t: GuideTopic): GuideStep =
    if (t.pages.size == 1) GuideStep.Page(t.pages.single(), emptyList()) else GuideStep.Topic(t.name)

private fun guideStep(code: String): GuideStep? {
    val parts = code.split(STEP_SEP)
    return when {
        parts.size == 2 && parts[0] == "t" -> GuideStep.Topic(parts[1])
        parts.size == 3 && parts[0] == "p" -> GuideStep.Page(parts[1], parts[2].split(' ').filter { it.isNotEmpty() })
        else -> null
    }
}

/**
 * Guides (owner 12-07 "Proceed", make-it-work trinity, guide-test-1): official first-aid and survival pages, word for
 * word, browsed like a shipped first-aid app's table of contents. Emergency tiles and the topic index open pages in at
 * most two taps; typing filters pages by topic names and headings (`guide/GuideFilter`), or, with the meaning model on
 * the phone, by guide-challenge-4's revised search (`guide/GuideRevised`: the names-only hybrid decides whether anything
 * is listed, the owner's hidden tags and meaning order it), and never answers a question. No chat model.
 * Copied from the approved prototype `tools/knowledge/source-pilot/guide_prototype.html`.
 *
 * [library] shows the library passage search (AskScreen) in Guides' place, with Back; Home and Mesh open it when
 * they pass a query. Back returns to where the user was, page by page. [openTopic] (a tile on the EMERGENCY screen)
 * opens that topic over the index ("" the index alone), and [onTopicOpened] clears the request.
 */
@Composable
fun GuidesScreen(
    modifier: Modifier = Modifier,
    library: Boolean,
    onLibrary: (Boolean) -> Unit,
    onOpen: (Long, String) -> Unit,
    onOpenZim: (zimFile: String, path: String, query: String) -> Unit,
    openTopic: String? = null,
    onTopicOpened: () -> Unit = {},
) {
    val ctx = LocalContext.current
    val load by produceState<GuideLoad>(GuideStore.cached()?.let { GuideLoad.Ready(it) } ?: GuideLoad.Loading) {
        value = GuideStore.load(ctx)?.let { GuideLoad.Ready(it) } ?: GuideLoad.Failed
    }
    // Declared before the library and loading branches, so the filter and the back stack outlive them.
    var query by rememberSaveable { mutableStateOf("") }
    val stack = rememberSaveable(
        saver = listSaver<SnapshotStateList<String>, String>(save = { it.toList() }, restore = { it.toMutableStateList() }),
    ) { mutableStateListOf() }
    // Each opened screen keeps its own scroll while another is on top of it, like Navigation's back stack.
    val views = rememberSaveableStateHolder()
    val keyboard = LocalSoftwareKeyboardController.current
    val push: (GuideStep) -> Unit = { keyboard?.hide(); stack.add(it.code()) }
    val pop: () -> Unit = { stack.removeLastOrNull()?.let { views.removeState("${stack.size}:$it") } }
    val openLibrary: () -> Unit = {
        keyboard?.hide()
        // The guide filter's words go to the library search, which searches them at once.
        if (query.isNotBlank()) AskSession.get(ctx).let { it.query = query.trim(); it.search() }
        onLibrary(true)
    }
    BackHandler(enabled = stack.isNotEmpty()) { pop() }
    // Back from a filtered list returns to the index, as a search field's Back does.
    BackHandler(enabled = stack.isEmpty() && query.isNotEmpty()) { query = "" }

    if (library) {
        LibrarySearch(modifier, onClose = { onLibrary(false) }, onOpen = onOpen, onOpenZim = onOpenZim)
        return
    }
    val guides = when (val l = load) {
        GuideLoad.Loading -> {
            Box(modifier.fillMaxSize(), contentAlignment = Alignment.Center) { CircularProgressIndicator() }
            return
        }
        GuideLoad.Failed -> {
            Column(modifier.fillMaxSize().padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                Text(GuideText.LOAD_FAILED, style = MaterialTheme.typography.titleMedium, color = MaterialTheme.colorScheme.error)
                OutlinedButton(onClick = openLibrary, modifier = Modifier.heightIn(min = 48.dp)) { Text(GuideText.SEARCH_LIBRARY) }
            }
            return
        }
        is GuideLoad.Ready -> l.guides
    }
    // From the EMERGENCY screen: the index, with that topic alone over it ("" = the index only), so Back returns to the
    // index, as in the Guides tab.
    LaunchedEffect(openTopic, guides) {
        if (openTopic == null) return@LaunchedEffect
        query = ""
        while (stack.isNotEmpty()) pop()
        guides.topicByName[openTopic]?.let { push(guideOpen(it)) }
        onTopicOpened()
    }

    val top = stack.lastOrNull()
    views.SaveableStateProvider(if (top == null) "browse" else "${stack.size - 1}:$top") {
        val step = top?.let { guideStep(it) }
        val topic = (step as? GuideStep.Topic)?.let { guides.topicByName[it.name] }
        val page = (step as? GuideStep.Page)?.let { guides.byId[it.id] }
        when {
            top == null -> GuideBrowse(
                guides = guides,
                query = query,
                onQuery = { query = it },
                onTopic = { t -> push(guideOpen(t)) },
                onResult = { hit -> push(GuideStep.Page(hit.id, hit.terms)) },
                onLibrary = openLibrary,
                modifier = modifier,
            )
            topic != null -> GuideTopicView(guides, topic, onPage = { push(GuideStep.Page(it, emptyList())) }, onBack = pop, modifier = modifier)
            page != null -> GuidePageView(page, (step as GuideStep.Page).terms, onBack = pop, modifier = modifier)
            // Only after the guides changed under a saved back stack.
            else -> Column(modifier.fillMaxSize().padding(horizontal = 16.dp)) {
                BackButton(pop)
                Text("This guide is not on this phone any more.", style = MaterialTheme.typography.bodyLarge)
            }
        }
    }
}

/** The index (emergency tiles, then every topic by area) or, while text is typed, the pages that hold its words. */
@Composable
private fun GuideBrowse(
    guides: Guides,
    query: String,
    onQuery: (String) -> Unit,
    onTopic: (GuideTopic) -> Unit,
    onResult: (GuideFilter.Hit) -> Unit,
    onLibrary: () -> Unit,
    modifier: Modifier,
) {
    val ctx = LocalContext.current
    // Push-to-talk, as in library search (owner 12-01): one phrase per tap, and the words only fill the filter. Nothing
    // opens and nothing is read aloud by itself. Never used for mesh messages.
    val ptt = remember { PushToTalk.get(ctx) }
    val talk by ptt.state.collectAsState()
    var heard by rememberSaveable { mutableStateOf<String?>(null) }
    var micRefused by rememberSaveable { mutableStateOf(false) }
    val askMic = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { ok ->
        micRefused = !ok
        if (ok) ptt.start()
    }
    LaunchedEffect(Unit) { ptt.refresh() }
    LaunchedEffect(talk) {
        val h = talk as? PushToTalk.State.Heard ?: return@LaunchedEffect
        onQuery(h.text)
        heard = h.text
        ptt.consumed()
    }
    // Meaning search (guide-challenge-4's revised) when its model is on the phone and its vectors match these pages;
    // word search otherwise, and the screen says which.
    val meaningState by GuideMeaning.state.collectAsState()
    LaunchedEffect(Unit) { GuideMeaning.prepare(ctx) }
    val meaning = (meaningState as? GuideMeaning.State.Ready)?.meaning
    val revised = guides.revised
    var result by remember { mutableStateOf<GuideFilter.Result?>(null) }
    LaunchedEffect(guides, query, meaning, revised) {
        if (query.isBlank()) { result = null; return@LaunchedEffect }
        if (meaning == null || revised == null) { result = guides.filter.filter(query); return@LaunchedEffect }
        delay(MEANING_PAUSE_MS)        // typing: embed once the words stop changing
        result = withContext(Dispatchers.Default) { runCatching { revised.filter(query, meaning.queryVector(query)) }.getOrNull() }
            ?: guides.filter.filter(query)
    }
    // A new filter shows its list from the top; coming back from a page keeps the place.
    val list = rememberLazyListState()
    var shownQuery by rememberSaveable { mutableStateOf(query) }
    LaunchedEffect(query) { if (query != shownQuery) { shownQuery = query; list.scrollToItem(0) } }
    val keyboard = LocalSoftwareKeyboardController.current
    val dim = MaterialTheme.colorScheme.onSurfaceVariant

    Column(modifier.fillMaxSize().imePadding().padding(horizontal = 16.dp)) {
        Text(GuideText.HEADER, Modifier.padding(top = 8.dp, bottom = 6.dp), style = MaterialTheme.typography.bodyMedium, color = dim)
        Row(verticalAlignment = Alignment.CenterVertically) {
            OutlinedTextField(
                value = query,
                onValueChange = { onQuery(it); heard = null },
                placeholder = { Text(GuideText.PLACEHOLDER) },
                singleLine = true,
                keyboardOptions = KeyboardOptions(imeAction = ImeAction.Search),
                keyboardActions = KeyboardActions(onSearch = { keyboard?.hide() }),
                trailingIcon = if (query.isEmpty()) null else {
                    { IconButton(onClick = { onQuery(""); heard = null }) { Icon(Icons.Filled.Clear, contentDescription = "Clear") } }
                },
                modifier = Modifier.weight(1f),
            )
            val listening = talk is PushToTalk.State.Listening || talk is PushToTalk.State.Loading
            IconButton(
                enabled = talk !is PushToTalk.State.NoModel,
                onClick = {
                    when {
                        listening -> ptt.stop()
                        ptt.micAllowed() -> { heard = null; ptt.start() }
                        else -> askMic.launch(android.Manifest.permission.RECORD_AUDIO)
                    }
                },
            ) {
                Icon(
                    if (listening) BastionIcons.Stop else BastionIcons.Mic,
                    contentDescription = if (listening) "Stop listening" else "Speak a topic",
                )
            }
        }
        Text(if (meaning != null && revised != null) GuideText.HINT_MEANING else GuideText.HINT, Modifier.padding(top = 4.dp), style = MaterialTheme.typography.bodySmall, color = dim)
        GuideVoiceLine(talk, heard?.takeIf { it == query }, micRefused)
        GuideText.searchMode(meaningState, guides.meaningRefused)?.let {
            Text(it, Modifier.padding(top = 2.dp), style = MaterialTheme.typography.bodySmall, color = dim)
        }
        LazyColumn(
            Modifier.weight(1f).fillMaxWidth(),
            state = list,
            contentPadding = PaddingValues(top = 8.dp, bottom = 24.dp),
        ) {
            val shown = result
            if (shown == null) topicIndex(guides, onTopic, onLibrary)
            else results(guides, shown, onResult, onShowAll = { onQuery(""); heard = null }, onLibrary = onLibrary)
        }
    }
}

private fun LazyListScope.topicIndex(guides: Guides, onTopic: (GuideTopic) -> Unit, onLibrary: () -> Unit) {
    val tiles = guides.pinned.mapNotNull { guides.topicByName[it] }
    if (tiles.isNotEmpty()) {
        item { ListHeading(GuideText.EMERGENCIES) }
        items(tiles.chunked(2)) { pair -> TileRow(pair, onTopic) }
    }
    item { ListHeading(GuideText.ALL_TOPICS) }
    guides.topics.groupBy { it.area }.toSortedMap().forEach { (area, topics) ->
        item(key = "area:$area") {
            Text(
                area,
                Modifier.padding(top = 18.dp, bottom = 2.dp).semantics { heading() },
                style = MaterialTheme.typography.labelLarge,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
        items(topics, key = { "topic:" + it.name }) { t -> TopicRow(t, onTopic) }
    }
    item { LibraryEntry(onLibrary) }
    if (guides.refused.isNotEmpty()) item {
        Text(
            GuideText.refused(guides.refused.size),
            Modifier.padding(top = 12.dp),
            style = MaterialTheme.typography.bodySmall,
            color = MaterialTheme.colorScheme.error,
        )
    }
}

private fun LazyListScope.results(
    guides: Guides,
    result: GuideFilter.Result,
    onResult: (GuideFilter.Hit) -> Unit,
    onShowAll: () -> Unit,
    onLibrary: () -> Unit,
) {
    if (result.unknownWords.isNotEmpty()) item {
        Surface(
            color = MaterialTheme.colorScheme.surfaceVariant,
            shape = MaterialTheme.shapes.small,
            modifier = Modifier.fillMaxWidth().padding(vertical = 8.dp),
        ) {
            Text(GuideText.unknown(result.unknownWords), Modifier.padding(10.dp), style = MaterialTheme.typography.bodyMedium)
        }
    }
    if (result.hits.isEmpty()) {
        item {
            Column(Modifier.padding(vertical = 12.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                Text(GuideText.NO_MATCH, style = MaterialTheme.typography.titleSmall)
                OutlinedButton(onClick = onShowAll, modifier = Modifier.heightIn(min = 48.dp)) { Text(GuideText.SHOW_ALL) }
                OutlinedButton(onClick = onLibrary, modifier = Modifier.heightIn(min = 48.dp)) { Text(GuideText.SEARCH_LIBRARY) }
            }
        }
        return
    }
    item {
        ListHeading(
            when {
                result.meaning -> GuideText.RESULTS_MEANING
                result.unknownWords.isEmpty() -> GuideText.RESULTS
                else -> GuideText.RESULTS_PARTIAL
            },
        )
    }
    items(result.hits, key = { it.id }) { hit ->
        val page = guides.byId.getValue(hit.id)
        Card(onClick = { onResult(hit) }, modifier = Modifier.fillMaxWidth().padding(bottom = 10.dp)) {
            Column(Modifier.padding(horizontal = 14.dp, vertical = 12.dp), verticalArrangement = Arrangement.spacedBy(2.dp)) {
                Text(page.title, style = MaterialTheme.typography.titleMedium)
                Text(
                    when {
                        hit.words.isEmpty() -> GuideText.meaningFound(page)
                        result.meaning -> GuideText.wordsMatched(page, hit.words)
                        else -> GuideText.wordsFound(page, hit.words)
                    },
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
        }
    }
    item {
        Column(Modifier.padding(top = 4.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
            OutlinedButton(onClick = onShowAll, modifier = Modifier.heightIn(min = 48.dp)) { Text(GuideText.SHOW_ALL) }
            OutlinedButton(onClick = onLibrary, modifier = Modifier.heightIn(min = 48.dp)) { Text(GuideText.SEARCH_LIBRARY) }
        }
    }
}

@Composable
private fun ListHeading(text: String) {
    Text(
        text,
        Modifier.padding(top = 16.dp, bottom = 10.dp).semantics { heading() },
        style = MaterialTheme.typography.titleLarge,
        fontWeight = FontWeight.Bold,
    )
}

/** Two red emergency tiles side by side, the same height (also on Home). */
@Composable
internal fun TileRow(pair: List<GuideTopic>, onTopic: (GuideTopic) -> Unit) {
    Row(
        Modifier.fillMaxWidth().height(IntrinsicSize.Min).padding(bottom = 10.dp),
        horizontalArrangement = Arrangement.spacedBy(10.dp),
    ) {
        pair.forEach { t ->
            Button(
                onClick = { onTopic(t) },
                modifier = Modifier.weight(1f).fillMaxHeight().heightIn(min = 76.dp),
                shape = RoundedCornerShape(10.dp),
                colors = ButtonDefaults.buttonColors(containerColor = EmergencyRed, contentColor = Color.White),
                contentPadding = PaddingValues(14.dp),
            ) {
                Text(t.name, Modifier.fillMaxWidth(), style = MaterialTheme.typography.bodyLarge, fontWeight = FontWeight.Bold, textAlign = TextAlign.Start)
            }
        }
        if (pair.size == 1) Spacer(Modifier.weight(1f))
    }
}

@Composable
private fun TopicRow(t: GuideTopic, onTopic: (GuideTopic) -> Unit) {
    Column {
        Row(
            Modifier.fillMaxWidth().heightIn(min = 52.dp).clickable(role = Role.Button) { onTopic(t) }.padding(vertical = 10.dp, horizontal = 2.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Text(t.name, Modifier.weight(1f), style = MaterialTheme.typography.bodyLarge)
            Text(
                GuideText.pageCount(t.pages.size) + " ›",
                Modifier.padding(start = 10.dp),
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                maxLines = 1,
            )
        }
        HorizontalDivider()
    }
}

/** The library passage search and its tools, below the index. */
@Composable
private fun LibraryEntry(onLibrary: () -> Unit) {
    Column(Modifier.padding(top = 24.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
        OutlinedButton(onClick = onLibrary, modifier = Modifier.heightIn(min = 48.dp)) { Text(GuideText.SEARCH_LIBRARY) }
        Text(GuideText.LIBRARY_NOTE, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
    }
}

@Composable
private fun GuideVoiceLine(talk: PushToTalk.State, heard: String?, micRefused: Boolean) {
    val line = when {
        talk is PushToTalk.State.Listening -> "Listening… " + talk.partial.ifBlank { "say a topic" }
        talk is PushToTalk.State.Loading -> "Opening the microphone…"
        talk is PushToTalk.State.Failed -> talk.reason
        talk is PushToTalk.State.NoModel -> talk.reason
        micRefused -> "The microphone is not allowed. Allow it in Phone settings to speak a topic."
        heard != null -> "Heard “$heard”. Change the text if it is wrong."
        else -> null
    } ?: return
    Text(line, Modifier.padding(top = 4.dp), style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
    if (talk is PushToTalk.State.Listening) Text(
        SpeechText.PRIVACY, style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant,
    )
}

@Composable
private fun BackButton(onBack: () -> Unit) {
    TextButton(onClick = onBack, modifier = Modifier.heightIn(min = 48.dp)) { Text("‹ Back") }
}

/** A topic with several pages: each page's title, publisher and date; a tap opens it. */
@Composable
private fun GuideTopicView(guides: Guides, topic: GuideTopic, onPage: (String) -> Unit, onBack: () -> Unit, modifier: Modifier) {
    Column(modifier.fillMaxSize().padding(horizontal = 16.dp)) {
        BackButton(onBack)
        LazyColumn(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(10.dp), contentPadding = PaddingValues(bottom = 24.dp)) {
            item { Text(topic.name, Modifier.semantics { heading() }, style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold) }
            items(topic.pages.mapNotNull { guides.byId[it] }, key = { it.id }) { p ->
                Card(onClick = { onPage(p.id) }, modifier = Modifier.fillMaxWidth()) {
                    Column(Modifier.padding(horizontal = 14.dp, vertical = 12.dp), verticalArrangement = Arrangement.spacedBy(2.dp)) {
                        Text(p.title, style = MaterialTheme.typography.titleMedium)
                        Text(GuideText.listLine(p), style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    }
                }
            }
        }
    }
}

/** One item of the reader's list: a section's heading, or one of its rows. */
private sealed interface ReaderItem {
    data class Heading(val section: Int, val crumb: String?, val title: String) : ReaderItem
    data class Line(val row: GuideRow) : ReaderItem
}

/** Title and the page's facts come before the sections. */
private const val READER_HEAD_ITEMS = 2

/**
 * An official page, every section in order and word for word. Opened from a filter result it starts at the first
 * section whose heading holds a matched word; from the index, at the top. The source address is plain text: BASTION
 * never opens a link (it never connects to the internet).
 */
@Composable
private fun GuidePageView(page: GuidePage, terms: List<String>, onBack: () -> Unit, modifier: Modifier) {
    val target = remember(page, terms) { page.targetSection(terms) }
    val content = remember(page) {
        val out = ArrayList<ReaderItem>()
        val starts = IntArray(page.sections.size)
        page.sections.forEachIndexed { i, s ->
            starts[i] = out.size
            if (s.path.isNotEmpty()) out += ReaderItem.Heading(i, s.path.dropLast(1).joinToString(" › ").ifEmpty { null }, s.path.last())
            s.rows.forEach { out += ReaderItem.Line(it) }
        }
        out to starts
    }
    val (entries, starts) = content
    val list = rememberLazyListState(initialFirstVisibleItemIndex = if (target > 0) READER_HEAD_ITEMS + starts[target] else 0)
    val today = remember { LocalDate.now() }
    val dim = MaterialTheme.colorScheme.onSurfaceVariant
    // Back and an out-of-date banner stay in view however far the page is scrolled.
    Column(modifier.fillMaxSize().padding(horizontal = 16.dp)) {
        BackButton(onBack)
        GuideText.stale(page, today)?.let { line ->
            Surface(color = MaterialTheme.colorScheme.errorContainer, shape = MaterialTheme.shapes.small, modifier = Modifier.padding(bottom = 6.dp)) {
                Text(
                    line,
                    Modifier.fillMaxWidth().padding(8.dp),
                    style = MaterialTheme.typography.labelLarge,
                    color = MaterialTheme.colorScheme.onErrorContainer,
                )
            }
        }
        LazyColumn(Modifier.weight(1f), state = list, verticalArrangement = Arrangement.spacedBy(8.dp), contentPadding = PaddingValues(bottom = 24.dp)) {
            item { Text(page.title, Modifier.semantics { heading() }, style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold) }
            item {
                Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
                    Surface(color = MaterialTheme.colorScheme.secondaryContainer, shape = MaterialTheme.shapes.small) {
                        Text(
                            GuideText.BADGE,
                            Modifier.padding(horizontal = 8.dp, vertical = 2.dp),
                            style = MaterialTheme.typography.labelLarge,
                            fontWeight = FontWeight.Bold,
                            color = MaterialTheme.colorScheme.onSecondaryContainer,
                        )
                    }
                    Text(page.publisher, style = MaterialTheme.typography.bodyMedium)
                    GuideText.reviewed(page)?.let { Text(it, style = MaterialTheme.typography.bodySmall, color = dim) }
                    Text(GuideText.checked(page), style = MaterialTheme.typography.bodySmall, color = dim)
                    SelectionContainer { Text(GuideText.source(page), style = MaterialTheme.typography.bodySmall, color = dim) }
                }
            }
            items(entries) { item ->
                when (item) {
                    is ReaderItem.Heading -> SectionHeading(item, highlighted = item.section == target)
                    is ReaderItem.Line -> GuideRowView(item.row)
                }
            }
            item {
                Column(Modifier.padding(top = 20.dp)) {
                    HorizontalDivider()
                    SelectionContainer {
                        Text(GuideText.footer(page), Modifier.padding(top = 10.dp), style = MaterialTheme.typography.bodySmall, color = dim)
                    }
                }
            }
        }
    }
}

@Composable
private fun SectionHeading(h: ReaderItem.Heading, highlighted: Boolean) {
    Column(Modifier.padding(top = 12.dp), verticalArrangement = Arrangement.spacedBy(2.dp)) {
        h.crumb?.let { Text(it, style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant) }
        Text(
            h.title,
            Modifier.semantics { heading() },
            style = MaterialTheme.typography.titleMedium,
            fontWeight = FontWeight.SemiBold,
            color = if (highlighted) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.onSurface,
        )
    }
}

/** A row as the publisher wrote it: paragraphs, list lines, a tinted warning, or a whole table. */
@Composable
private fun GuideRowView(row: GuideRow) {
    val body = MaterialTheme.typography.bodyLarge
    when (row.kind) {
        GuideRow.Kind.PROSE -> Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
            row.text.split('\n').filter { it.isNotBlank() }.forEach { Text(it, style = body) }
        }
        GuideRow.Kind.LIST -> Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
            row.text.split('\n').filter { it.isNotBlank() }.forEach { line ->
                val indent = line.length - line.trimStart().length
                Text(line.trimStart(), Modifier.padding(start = (indent * 8).dp), style = body)
            }
        }
        GuideRow.Kind.WARNING -> Surface(
            color = MaterialTheme.colorScheme.errorContainer,
            shape = MaterialTheme.shapes.small,
            modifier = Modifier.fillMaxWidth(),
        ) {
            Text(row.text, Modifier.padding(10.dp), style = body, color = MaterialTheme.colorScheme.onErrorContainer)
        }
        GuideRow.Kind.TABLE -> GuideTable(row)
    }
}

/** A whole table, never cut: wider than the screen scrolls sideways. Drawn as a grid only when its cells match its text. */
@Composable
private fun GuideTable(row: GuideRow) {
    val cells = row.cells?.takeIf { GuideText.cellsMatch(row) }
    if (cells == null) {
        Text(row.text, style = MaterialTheme.typography.bodyMedium)
        return
    }
    Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
        row.caption?.let { Text(it, style = MaterialTheme.typography.titleSmall, fontWeight = FontWeight.Bold) }
        Column(Modifier.horizontalScroll(rememberScrollState())) {
            cells.forEachIndexed { i, line ->
                Row(Modifier.height(IntrinsicSize.Min)) {
                    line.forEach { cell ->
                        Surface(border = BorderStroke(0.5.dp, MaterialTheme.colorScheme.outlineVariant), modifier = Modifier.fillMaxHeight()) {
                            Text(
                                cell,
                                Modifier.width(140.dp).padding(6.dp),
                                style = MaterialTheme.typography.bodyMedium,
                                fontWeight = if (i == 0) FontWeight.Bold else null,
                            )
                        }
                    }
                }
            }
        }
    }
}

/** Library passage search (the former Ask tab), opened from Guides with Back. */
@Composable
private fun LibrarySearch(
    modifier: Modifier,
    onClose: () -> Unit,
    onOpen: (Long, String) -> Unit,
    onOpenZim: (zimFile: String, path: String, query: String) -> Unit,
) {
    SecureScreen()
    BackHandler(onBack = onClose)
    Column(modifier.fillMaxSize()) {
        Row(Modifier.padding(horizontal = 8.dp), verticalAlignment = Alignment.CenterVertically) {
            BackButton(onClose)
            Column(Modifier.padding(start = 4.dp)) {
                Text(GuideText.LIBRARY_TITLE, Modifier.semantics { heading() }, style = MaterialTheme.typography.titleMedium)
                Text(GuideText.LIBRARY_LINE, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
        }
        AskScreen(Modifier.weight(1f), onOpen = onOpen, onOpenZim = onOpenZim)
    }
}

/** How long typing must pause before the question is embedded (meaning search). */
private const val MEANING_PAUSE_MS = 250L
