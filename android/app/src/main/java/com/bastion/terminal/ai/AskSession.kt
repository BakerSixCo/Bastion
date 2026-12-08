package com.bastion.terminal.ai

import android.content.Context
import android.os.SystemClock
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import com.bastion.terminal.mesh.MeshAutoResponder
import com.bastion.terminal.mesh.RadioCardFallback
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import java.time.LocalDate
import java.util.Locale

/**
 * The Ask screen's state and work, scoped to the app process instead of the
 * screen: switching tabs or opening a cited source no longer discards the
 * answer or cancels a running generation. State fields are Compose state so
 * the screen recomposes from them.
 */
class AskSession private constructor(context: Context) {
    private val app = context.applicationContext
    private val ai = LocalAi.get(context)
    private val retriever = Retriever(context)
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.Main)

    var query by mutableStateOf("")
    var askedFor by mutableStateOf("")
        private set
    var passages by mutableStateOf<List<Passage>>(emptyList())
        private set
    var searched by mutableStateOf(false)
        private set
    /** Counts finished searches, so the screen can show each new result list from its top. */
    var searchNo by mutableIntStateOf(0)
        private set
    var searching by mutableStateOf(false)
        private set
    var answer by mutableStateOf("")
        private set
    var answerError by mutableStateOf<String?>(null)
        private set
    var stats by mutableStateOf<GenerationStats?>(null)
        private set
    var modelLabel by mutableStateOf("")
        private set
    var check by mutableStateOf<Grounding.CitationCheck?>(null)
        private set
    var generating by mutableStateOf(false)
        private set
    /** Set when the model wrote an answer but the code checks withheld it (see [CheckedAnswer]). */
    var withheld by mutableStateOf<CheckedAnswer.Decision?>(null)
        private set
    /** What the checked answer is doing now ("Understanding the question…"), while [generating]. */
    var stage by mutableStateOf("")
        private set
    /** The verified card shown as the answer, when one matched (see [CardRouter]). */
    var card by mutableStateOf<Card?>(null)
        private set

    var cardChoices by mutableStateOf<List<Card>>(emptyList())
        private set

    /**
     * Source cards for the last search (debug builds only, [SourceCardPolicy]): a list the user picks from. A search
     * never opens one; only [openSource], from the user's tap, does.
     */
    internal var sources by mutableStateOf<SourceView?>(null)
        private set

    internal fun openSource(id: String) { sources = sources?.open(id) }

    internal fun closeSource() { sources = sources?.close() }

    fun chooseCard(choice: Card) {
        if (generating || searching || choice !in cardChoices) return
        cardChoices = emptyList()
        showCard(choice)
    }

    private fun showCard(choice: Card) {
        card = choice
        answer = CardRouter.text(choice)
        SearchDiagnostics.detail(SearchEvent.ASK) { "verified card: ${choice.id}" }
    }

    private var job: Job? = null
    private var running: LocalModel? = null

    private fun resetAnswer() {
        answer = ""; answerError = null; stats = null; check = null; withheld = null; stage = ""; card = null
        cardChoices = emptyList()
    }

    fun search() {
        if (query.isBlank() || generating) return
        val q = query
        scope.launch {
            searching = true
            resetAnswer()
            askedFor = q
            sources = null
            val started = SystemClock.elapsedRealtime()
            passages = retriever.retrieve(q)
            // Code only (no model): the list works on every phone and in airplane mode.
            if (SourceCardPolicy.enabled) {
                val loaded = withContext(Dispatchers.IO) { SourceCardStore.load(app) }
                sources = SourceView.search(q, loaded.cards, LocalDate.now(), loaded.refused)
                SearchDiagnostics.detail(SearchEvent.ASK) { "source cards listed ${sources?.entries?.map { it.id }}" }
            }
            searched = true
            searching = false
            searchNo++
            SearchDiagnostics.counts(SearchEvent.ASK, passages.size, SystemClock.elapsedRealtime() - started)
            SearchDiagnostics.detail(SearchEvent.ASK) {
                "retrieved ${passages.size} | zimArticles=${retriever.lastZimArticles} | ${passages.map { it.label }}"
            }
            SearchDiagnostics.detail(SearchEvent.ASK) { "choice ${retriever.lastChoice}" }
        }
    }

    fun answer() {
        if (generating || passages.isEmpty()) return
        resetAnswer()
        generating = true
        val sources = passages
        val question = askedFor
        job = scope.launch {
            // Release builds have no chat model (AiAnswerPolicy.chatModelAllowed): code matching only, never a model.
            if (!AiAnswerPolicy.chatModelAllowed) {
                // Always a list the user picks from, never one card shown as the answer (source-cards design, 12-06).
                when (val match = codeRoute(question, CardStore.get(app))) {
                    is CardRoute.Found -> cardChoices = listOf(match.card)
                    is CardRoute.Menu -> cardChoices = match.cards
                    CardRoute.NoMatch -> answer = AiAnswerPolicy.NOT_VERIFIED
                }
                generating = false
                return@launch
            }
            val model = ai.obtain()
            if (model == null) {
                answerError = (ai.state.value as? AiState.Failed)?.reason ?: "Local AI is not available."
                generating = false
                return@launch
            }
            running = model
            modelLabel = model.label
            try {
                // Verified cards first (tools/knowledge): shown exactly as approved, never generated.
                stage = "Understanding the question…"
                val plan = QueryPlan.make(model, question)
                val cards = CardStore.get(app)
                if (cards.isNotEmpty()) {
                    stage = "Checking verified answers…"
                    when (val match = routeCard(model, question, cards, plan?.standalone)) {
                        is CardRoute.Found -> {
                            showCard(match.card)
                            return@launch
                        }
                        is CardRoute.Menu -> {
                            cardChoices = match.cards
                            return@launch
                        }
                        CardRoute.NoMatch -> Unit
                    }
                }
                // Release builds never show AI-written text (AiAnswerPolicy): no card matched, so read the sources.
                if (!AiAnswerPolicy.generationAllowed) { answer = AiAnswerPolicy.NOT_VERIFIED; return@launch }
                // Not streamed to the screen: the answer is checked first (CheckedAnswer.twoPaths), so
                // a wrong answer is never shown, even briefly. Anything that fails shows exactly
                // Grounding.NO_ANSWER. The search shown before (raw words) is the second path.
                if (plan == null) { answer = Grounding.NO_ANSWER; return@launch }
                val result = CheckedAnswer.twoPaths(
                    model, question, knownPlan = plan,
                    search = { wording, restated -> if (restated) retriever.retrieve(wording) else sources },
                    write = { ps ->
                        val sb = StringBuilder()
                        model.generate(Grounding.SYSTEM_INSTRUCTION, Grounding.userPrompt(question, ps), MAX_ANSWER_TOKENS).collect { sb.append(it) }
                        stats = model.lastStats()
                        sb.toString()
                    },
                    onStage = { stage = it },
                )
                if (result.failed != null && result.failed != CheckedAnswer.Failed.REFUSAL) {
                    withheld = CheckedAnswer.Decision(result.shown, result.failed, result.missing)
                }
                // The shown answer cites the restated search's passages: show those as the sources.
                if (result.isAnswer) passages = result.passages
                answer = result.shown
                check = Grounding.checkCitations(answer, if (result.isAnswer) result.passages else sources)
                SearchDiagnostics.detail(SearchEvent.ASK) {
                    "checked answer: stage=${result.stage} failed=${result.failed} missing=${result.missing}"
                }
                // One line per answer for benchmarking (no document text logged).
                SearchDiagnostics.detail(SearchEvent.ASK) {
                    "done ${model.label} | ${stats?.let(::statsLine)} | cited=${check?.cited} " +
                        "invalid=${check?.invalid} noAnswer=${check?.isNoAnswer} withheld=${withheld?.failed}"
                }
            } catch (c: CancellationException) {
                answerError = "Stopped."
                throw c
            } catch (t: Throwable) {
                answerError = "Generation failed: ${t.message ?: t.javaClass.simpleName}"
            } finally {
                running = null
                generating = false
            }
        }
    }

    fun stop() {
        running?.cancel()
        job?.cancel()
    }

    companion object {
        /**
         * The card match with no model: the radio's code-only matcher (exact title or asked wording, then the code
         * shortlist and subject check, then a short menu), measured by `RadioCardCodeEvalTest` at 0 wrong cards.
         */
        internal fun codeRoute(question: String, cards: List<Card>): CardRoute =
            when (val match = MeshAutoResponder.matchCard(question, cards)) {
                is MeshAutoResponder.CardMatch.Found -> CardRoute.Found(match.card)
                is MeshAutoResponder.CardMatch.Menu -> CardRoute.Menu(match.cards)
                MeshAutoResponder.CardMatch.NotCovered -> CardRoute.NoMatch
            }

        internal suspend fun routeCard(
            model: LocalModel, question: String, cards: List<Card>, restated: String? = null,
        ): CardRoute {
            val candidates = CardRouter.candidates(question, cards, restated)
            val picked = CardRouter.pick(model, question, candidates) ?: return CardRoute.NoMatch
            if (CardRouter.subjectMatches(question, picked, restated) && CardChoiceEvidence.supportsChoice(question, picked, cards)) {
                return CardRoute.Found(picked)
            }

            val choices = RadioCardFallback.menu(question, cards)
            return if (choices.isEmpty()) CardRoute.NoMatch else CardRoute.Menu(choices)
        }

        internal const val MAX_ANSWER_TOKENS = 384

        @Volatile private var inst: AskSession? = null

        fun get(context: Context): AskSession =
            inst ?: synchronized(this) { inst ?: AskSession(context.applicationContext).also { inst = it } }

        fun statsLine(s: GenerationStats): String {
            fun f(d: Double) = String.format(Locale.US, "%.1f", d)
            return buildList {
                s.loadSeconds?.let { add("load ${f(it)} s") }
                add("first text ${f(s.timeToFirstChunkSeconds)} s")
                add("total ${f(s.totalSeconds)} s")
                if (s.prefillTokens != null && s.prefillTokensPerSecond != null) add("prefill ${s.prefillTokens} tok @ ${f(s.prefillTokensPerSecond)}/s")
                if (s.decodeTokens != null && s.decodeTokensPerSecond != null) add("decode ${s.decodeTokens} tok @ ${f(s.decodeTokensPerSecond)}/s")
                s.processRssMb?.let { add("app RAM $it MB") }
            }.joinToString(" · ")
        }
    }
}


internal sealed interface CardRoute {
    data class Found(val card: Card) : CardRoute
    data class Menu(val cards: List<Card>) : CardRoute
    data object NoMatch : CardRoute
}
