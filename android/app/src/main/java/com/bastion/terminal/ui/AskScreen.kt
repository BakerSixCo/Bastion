package com.bastion.terminal.ui

import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import com.bastion.terminal.speech.PushToTalk
import com.bastion.terminal.speech.SpeechText
import kotlinx.coroutines.delay
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import com.bastion.terminal.ai.AiState
import com.bastion.terminal.ai.AskSession
import com.bastion.terminal.ai.Card as VerifiedCard
import com.bastion.terminal.ai.CheckedAnswer
import com.bastion.terminal.kiwix.ZimLibrary
import com.bastion.terminal.kiwix.ZimState
import com.bastion.terminal.ai.GenerationStats
import com.bastion.terminal.ai.Grounding
import com.bastion.terminal.ai.LocalAi
import com.bastion.terminal.ai.LocalModel
import com.bastion.terminal.ai.Passage
import com.bastion.terminal.ai.SourceCardStore
import com.bastion.terminal.ai.SourceTier
import com.bastion.terminal.mesh.MeshBridge
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue


@Composable
fun AskScreen(
    modifier: Modifier = Modifier,
    onOpen: (Long, String) -> Unit,
    onOpenZim: (zimFile: String, path: String, query: String) -> Unit,
) {
    val ctx = LocalContext.current
    val ai = remember { LocalAi.get(ctx) }
    val aiState by ai.state.collectAsState()
    val zimState by remember { ZimLibrary.get(ctx) }.state.collectAsState()
    // App-scoped: survives tab switches and opening a source.
    val s = remember { AskSession.get(ctx) }
    var showBleach by rememberSaveable { mutableStateOf(false) }
    var showAngles by rememberSaveable { mutableStateOf(false) }
    var showBallistics by rememberSaveable { mutableStateOf(false) }
    var showSky by rememberSaveable { mutableStateOf(false) }
    // Ask keeps its scroll position while another tab is open (BastionApp's tab states), but a new search always
    // starts at the top, so its first result and the Sources heading are in view (found by the release smoke 12-01).
    // Push-to-talk: the phrase goes into the box, shown for 2 s ("Searching for ...") so a mishearing can be changed
    // before anything is searched (gap plan 4.3). Never used for mesh messages.
    val ptt = remember { PushToTalk.get(ctx) }
    val talk by ptt.state.collectAsState()
    var voiceSearch by remember { mutableStateOf<String?>(null) }
    var micRefused by rememberSaveable { mutableStateOf(false) }
    val askMic = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { ok ->
        micRefused = !ok
        if (ok) ptt.start()
    }
    LaunchedEffect(Unit) { ptt.refresh() }
    LaunchedEffect(talk) {
        val heard = talk as? PushToTalk.State.Heard ?: return@LaunchedEffect
        s.query = heard.text
        voiceSearch = heard.text
        ptt.consumed()
    }
    LaunchedEffect(voiceSearch) {
        val q = voiceSearch ?: return@LaunchedEffect
        delay(VOICE_PAUSE_MS)
        if (voiceSearch == q && s.query == q) s.search()
        voiceSearch = null
    }
    val list = rememberLazyListState()
    var shownSearch by rememberSaveable { mutableIntStateOf(-1) }
    LaunchedEffect(s.searchNo) {
        if (s.searchNo != shownSearch) { shownSearch = s.searchNo; list.scrollToItem(0) }
    }

    // A source card the user opened from the list (debug builds only): shown in Ask's place until Back, which
    // returns to the list where it was.
    val sources = s.sources
    val opened = sources?.opened
    if (sources != null && opened != null) {
        SourceCardScreen(
            card = opened,
            today = sources.today,
            seeAlso = sources.seeAlso,
            onOpen = { s.openSource(it) },
            onClose = { s.closeSource() },
            locate = { doc -> SourceCardStore.locate(ctx, doc) },
            modifier = modifier,
        )
        return
    }

    LazyColumn(
        modifier.fillMaxSize().padding(16.dp),
        state = list,
        verticalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        item {
            Card {
                Text(
                    listOfNotNull(aiIntro(aiState), zimIntro(zimState)).joinToString("\n"),
                    Modifier.padding(12.dp),
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
        }
        item {
            OutlinedTextField(
                value = s.query,
                onValueChange = { s.query = it; voiceSearch = null },   // typing cancels a spoken question's search
                label = { Text("Question or keywords") },
                modifier = Modifier.fillMaxWidth(),
                trailingIcon = {
                    // Push-to-talk (owner 12-01): one phrase per tap, shown here before anything is searched.
                    val listening = talk is PushToTalk.State.Listening || talk is PushToTalk.State.Loading
                    IconButton(
                        enabled = talk !is PushToTalk.State.NoModel && !s.searching && !s.generating,
                        onClick = {
                            when {
                                listening -> ptt.stop()
                                ptt.micAllowed() -> { voiceSearch = null; ptt.start() }
                                else -> askMic.launch(android.Manifest.permission.RECORD_AUDIO)
                            }
                        },
                    ) {
                        Icon(
                            if (listening) BastionIcons.Stop else BastionIcons.Mic,
                            contentDescription = if (listening) "Stop listening" else "Speak your question",
                        )
                    }
                },
            )
            VoiceLine(talk, voiceSearch, micRefused)
        }
        item {
            Button(
                enabled = s.query.isNotBlank() && !s.generating && !s.searching,
                onClick = { s.search() },
            ) { Text(if (zimState is ZimState.Ready) "Search library + reference" else "Search library") }
        }
        item {
            OutlinedButton(onClick = { showBleach = !showBleach }) {
                Text(if (showBleach) "Hide bleach calculator" else "Water: bleach calculator")
            }
        }
        if (showBleach) item { BleachCalculator() }
        item {
            OutlinedButton(onClick = { showAngles = !showAngles }) {
                Text(if (showAngles) "Hide angle calculator" else "Angles: MOA / MRAD")
            }
        }
        if (showAngles) item { AngleCalculator() }
        item {
            OutlinedButton(onClick = { showBallistics = !showBallistics }) {
                Text(if (showBallistics) "Hide ballistics" else "Ballistics: windage and elevation")
            }
        }
        if (showBallistics) item { BallisticCalculator() }
        item {
            OutlinedButton(onClick = { showSky = !showSky }) {
                Text(if (showSky) "Hide sky" else "Sky: north star, moon and twilight")
            }
        }
        if (showSky) item { SkyTool(onRead = { q -> s.query = q; s.search() }) }
        if (s.searching) item { LinearProgressIndicator(Modifier.fillMaxWidth()) }

        // Source cards (debug builds only): a list to pick from, never one card as the answer. With no candidate it
        // says "No matching source found", and the library search results follow below.
        if (!s.searching) sources?.let { view -> item { SourceChoices(view) { s.openSource(it) } } }

        if (s.searched && !s.searching && s.passages.isEmpty()) {
            item {
                Text(
                    "No matching passages — not enough local evidence to answer.",
                    color = MaterialTheme.colorScheme.error,
                )
            }
        }

        // Answer control and answer come before the sources: on a phone, anything below the sources is off screen
        // (found on the Galaxy S24+, owner 11-30).
        if (s.passages.isNotEmpty()) {
            item {
                AnswerControls(
                    aiState = aiState,
                    generating = s.generating,
                    onAnswer = { s.answer() },
                    onStop = { s.stop() },
                )
            }
        }

        if (s.cardChoices.isNotEmpty()) {
            item { Text("Not sure which card fits. These verified cards are close: tap the one that matches your question.", style = MaterialTheme.typography.labelLarge) }
            items(s.cardChoices, key = { it.id }) { choice ->
                OutlinedButton(onClick = { s.chooseCard(choice) }) { Text(choice.title) }
            }
        }

        if (s.answer.isNotEmpty() || s.answerError != null) {
            item { AnswerCard(s.answer, s.answerError, s.modelLabel, s.stats, s.check, s.generating, s.withheld, s.stage, s.card) }
            // A verified bleach answer comes with the calculator for other amounts of water.
            if (s.card?.id == "water-bleach-dose" && !showBleach) item { BleachCalculator() }
        }

        if (s.passages.isNotEmpty()) {
            item {
                Text(
                    // Release builds write no AI answers (AiAnswerPolicy), so they do not say the AI may use these.
                    if (com.bastion.terminal.ai.AiAnswerPolicy.generationAllowed) "Sources (${s.passages.size}) — these exact passages are what the local AI may use:"
                    else "Sources (${s.passages.size}) — the passages that match, from your library and references:",
                    style = MaterialTheme.typography.labelLarge,
                )
            }
            items(s.passages) { p ->
                SourceCard(p, cited = s.check?.cited?.contains(p.index) == true) {
                    val path = p.zimPath
                    // Highlight the key terms (not "the", "of" … from the raw question).
                    val hl = Grounding.keyTerms(s.askedFor).joinToString(" ")
                    val file = p.zimFile
                    if (path != null && file != null) onOpenZim(file, path, hl) else onOpen(p.docId, hl)
                }
            }
        }
    }
}

/**
 * The offline reference's state, only when it needs saying (owner 12-03: the list of every reference and which ones
 * answers may use took half the screen). A working reference says nothing; a missing or failed one is still shown.
 */
private fun zimIntro(z: ZimState): String? = when (z) {
    is ZimState.Ready -> null
    is ZimState.Opening -> "Opening the offline reference…"
    is ZimState.Copying -> "Copying the offline reference into BASTION (see Settings)…"
    is ZimState.Failed -> "Offline reference unavailable: ${z.reason}"
    is ZimState.NoZim -> "No offline reference (ZIM) added: add one in Settings."
}

/** Ask's only note in release builds (owner 12-03: one line, a warning, nothing about how Ask works). */
internal const val RELEASE_ASK_INTRO =
    "Confirm with a doctor or specialist if one is available. If not, check the original source."

private fun aiIntro(s: AiState): String = if (!com.bastion.terminal.ai.AiAnswerPolicy.generationAllowed) RELEASE_ASK_INTRO else when (s) {
    is AiState.NoModel ->
        "Local AI is not installed. Library search shows real matching passages from your library — " +
            "retrieval only, no generated answers. Import a model in Settings to enable answers."
    is AiState.Importing -> "A model is being imported (see Settings). Retrieval works meanwhile."
    is AiState.Ready, is AiState.Loaded, is AiState.Loading ->
        "Search first: library search shows the matching passages. Then the on-device model can answer " +
            "using only those passages, with [n] citations you can open. Nothing leaves this phone."
    is AiState.Failed -> "Local AI failed: ${s.reason}. Retrieval still works."
}

@Composable
private fun SourceCard(p: Passage, cited: Boolean, onClick: () -> Unit) {
    Card(
        modifier = Modifier.fillMaxWidth().clickable(onClick = onClick),
        colors = if (cited) CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)
        else CardDefaults.cardColors(),
    ) {
        Column(Modifier.padding(12.dp)) {
            Text(
                "[${p.index}] ${p.label}" + if (cited) "  · cited" else "",
                style = MaterialTheme.typography.titleSmall,
                color = MaterialTheme.colorScheme.primary,
            )
            if (p.sourceTier == SourceTier.HISTORIC) {
                Text(
                    "historic: may be outdated",
                    style = MaterialTheme.typography.labelMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
            Text(annotateSnippet(p.markedText, HighlightColor), style = MaterialTheme.typography.bodyMedium)
        }
    }
}

@Composable
private fun AnswerControls(aiState: AiState, generating: Boolean, onAnswer: () -> Unit, onStop: () -> Unit) {
    val context = androidx.compose.ui.platform.LocalContext.current
    val hasCards = remember(context) { com.bastion.terminal.ai.CardStore.get(context).isNotEmpty() }
    // Release builds never show AI-written answers (AiAnswerPolicy); the button only checks verified cards.
    val ai = com.bastion.terminal.ai.AiAnswerPolicy.generationAllowed
    if (!ai && !hasCards) {
        Text(
            "No verified answers on this phone yet. Read the sources below.",
            style = MaterialTheme.typography.bodySmall,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
        return
    }
    // Release builds have no chat model (AiAnswerPolicy.chatModelAllowed): verified cards are matched by code alone,
    // so there is no model state to show.
    if (!com.bastion.terminal.ai.AiAnswerPolicy.chatModelAllowed) {
        Button(enabled = !generating, onClick = onAnswer) { Text("Check verified answers") }
        return
    }
    when (aiState) {
        is AiState.NoModel, is AiState.Importing -> Text(
            "No local model installed — answers unavailable. The sources below are the evidence.",
            style = MaterialTheme.typography.bodySmall,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
        else -> Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Button(enabled = !generating, onClick = onAnswer) {
                    Text(if (ai) "AI answer from sources below (test build)" else "Check verified answers")
                }
                if (generating) OutlinedButton(onClick = onStop) { Text("Stop") }
            }
            if (aiState is AiState.Loading) {
                Text("Loading model into memory — the first load can take a while…", style = MaterialTheme.typography.bodySmall)
                LinearProgressIndicator(Modifier.fillMaxWidth())
            } else if (generating) {
                LinearProgressIndicator(Modifier.fillMaxWidth())
            }
        }
    }
}

@Composable
private fun AnswerCard(
    answer: String,
    error: String?,
    label: String,
    stats: GenerationStats?,
    check: Grounding.CitationCheck?,
    generating: Boolean,
    withheld: CheckedAnswer.Decision?,
    stage: String,
    card: VerifiedCard?,
) {
    Card {
        Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
            Text(if (com.bastion.terminal.ai.AiAnswerPolicy.chatModelAllowed) "Local AI answer" else "Verified answers", style = MaterialTheme.typography.titleSmall, color = MaterialTheme.colorScheme.primary)
            if (generating) Text(
                (stage.ifEmpty { "Starting…" }) + " Answers are checked before they are shown.",
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
            if (card != null) Text(
                "Verified answer · " + card.title,
                style = MaterialTheme.typography.labelLarge,
                color = MaterialTheme.colorScheme.primary,
            )
            if (answer.isNotEmpty()) Text(answer, style = MaterialTheme.typography.bodyMedium)
            card?.let { c ->
                Text("Source: " + c.sources.joinToString("; "), style = MaterialTheme.typography.bodySmall)
                c.quotes.forEach { q ->
                    Text("“" + q.text + "”", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                }
                Text(
                    "Prepared from official sources, quotes checked word for word, approved by the owner. Not written by the model.",
                    style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
            withheld?.let { Text(withheldReason(it), style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant) }
            error?.let { Text(it, color = MaterialTheme.colorScheme.error, style = MaterialTheme.typography.bodySmall) }
            if (!generating && check != null && card == null) {
                when {
                    withheld != null -> Unit
                    check.isNoAnswer -> Text(
                        "The model reports the sources don't answer this.",
                        style = MaterialTheme.typography.bodySmall,
                    )
                    check.cited.isEmpty() -> Text(
                        "This answer cites no source — treat it as unverified.",
                        color = MaterialTheme.colorScheme.error,
                        style = MaterialTheme.typography.bodySmall,
                    )
                    else -> Text(
                        "Cites sources ${check.cited.sorted().joinToString { "[$it]" }}. Open them to verify.",
                        style = MaterialTheme.typography.bodySmall,
                    )
                }
                if (check.tables.isNotEmpty()) Text(
                    Grounding.TABLE_NOTE + " Table source: " + check.tables.sorted().joinToString { "[$it]" } + ".",
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.error,
                )
                if (check.invalid.isNotEmpty()) Text(
                    "Warning: cites nonexistent source(s) ${check.invalid.sorted().joinToString { "[$it]" }}.",
                    color = MaterialTheme.colorScheme.error,
                    style = MaterialTheme.typography.bodySmall,
                )
            }
            if (label.isNotEmpty()) Text(
                "Generated on this device by $label. Not fact-checked — the sources are the record.",
                style = MaterialTheme.typography.labelSmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
            stats?.let {
                Text(AskSession.statsLine(it), style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
            // Hand a finished, grounded answer to the mesh (the user edits and sends it in Meshtastic).
            val ctx = LocalContext.current
            var meshOpen by rememberSaveable { mutableStateOf(false) }
            if (!generating && answer.isNotBlank() && check?.isNoAnswer != true && remember { MeshBridge.isInstalled(ctx) }) {
                OutlinedButton(onClick = { meshOpen = true }) { Text("Send to mesh…") }
            }
            if (meshOpen) MeshComposeDialog(initial = answer, onDismiss = { meshOpen = false })
        }
    }
}


/** One plain line on why a written answer was not shown. */
private fun withheldReason(d: CheckedAnswer.Decision): String = when (d.failed) {
    CheckedAnswer.Failed.SUBJECT -> "BASTION withheld the model's answer: the sources it used do not mention " +
        d.missing.joinToString(", ") { "“$it”" } + ", so they are about something else."
    CheckedAnswer.Failed.NUMBER -> "BASTION withheld the model's answer: it gave a number (" +
        d.missing.joinToString(", ") + ") that is not in the sources."
    CheckedAnswer.Failed.PAIR -> "BASTION withheld the model's answer: a number it gave (" +
        d.missing.joinToString(", ") + ") is in the sources, but not next to what you asked about."
    CheckedAnswer.Failed.OFF_TARGET -> "BASTION withheld the model's answer: on checking, it answers a different question than the one asked."
    CheckedAnswer.Failed.IDENTIFY -> "BASTION does not say whether a particular wild mushroom, plant or berry is safe to eat: " +
        "a description cannot identify it."
    else -> ""
}

/** Pause between hearing a question and searching for it, so a mishearing can be seen and changed. */
private const val VOICE_PAUSE_MS = 2_000L

@Composable
private fun VoiceLine(talk: PushToTalk.State, voiceSearch: String?, micRefused: Boolean) {
    val line = when {
        voiceSearch != null -> "Searching for “$voiceSearch” in 2 s. Change the text to stop it."
        talk is PushToTalk.State.Listening -> "Listening… " + talk.partial.ifBlank { "say your question" }
        talk is PushToTalk.State.Loading -> "Opening the microphone…"
        talk is PushToTalk.State.Failed -> talk.reason
        talk is PushToTalk.State.NoModel -> talk.reason
        micRefused -> "The microphone is not allowed. Allow it in Phone settings to speak questions."
        else -> null
    } ?: return
    Text(line, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant,
        modifier = Modifier.padding(top = 4.dp))
    if (talk is PushToTalk.State.Listening) Text(SpeechText.PRIVACY, style = MaterialTheme.typography.labelSmall,
        color = MaterialTheme.colorScheme.onSurfaceVariant)
}
