package com.bastion.terminal.mesh

import com.bastion.terminal.ai.CardChoiceEvidence
import android.app.Notification
import android.content.Context
import android.os.SystemClock
import com.bastion.terminal.ai.AskSession
import com.bastion.terminal.ai.Card
import com.bastion.terminal.ai.CardRouter
import com.bastion.terminal.ai.CardStore
import com.bastion.terminal.ai.LocalAi
import com.bastion.terminal.ai.LocalModel
import com.bastion.terminal.link.LinkClient
import com.bastion.terminal.link.TakContact
import com.bastion.terminal.nav.LocationSource
import com.bastion.terminal.nav.Nav
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.channels.Channel
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch
import kotlinx.coroutines.withTimeoutOrNull

/**
 * Answers commands that arrive over the mesh — for people who do **not**
 * have BASTION — and replies through the Meshtastic app.
 *
 * **Standing rule (owner, 2026-11-22): a leading symbol marks a message for
 * BASTION; everything else is ordinary chat and is never answered.**
 *   `?question`  request an approved card's radio version
 *   `@callsign`  where is that unit — `@base` for this phone (computed, not AI)
 *   `@gas`       the nearest place of a kind on the offline maps (fuel, hospital, pharmacy, water…)
 *   `+Name lat,lon`  save this pin on the map (nothing is sent back)
 * New actions get a new symbol; a word or a "looks like a question" guess is
 * never a trigger. (That guess was tried for an hour and withdrawn.)
 *
 * How it sends without a tap: Meshtastic's message notification carries a
 * "Reply" action (direct reply). BASTION fills it in and fires it. Meshtastic
 * still owns the radio.
 *
 * Guard rails — this transmits on the owner's behalf:
 * - Off by default; approved radios only; private channels only unless the
 *   owner also allows public ones.
 * - Questions can match a card by wording, by subject, or by local model choice.
 *   Replies contain approved radio lines, card titles, or a fixed notice.
 * - Positions and distances are computed ([Nav]), never generated.
 * - A few short numbered messages per card or navigation reply, marked "BASTION" / "NAV".
 * - One at a time, a small queue, a per-sender cool-down.
 */
object MeshAutoResponder {
    private const val PREFS = "mesh"
    private const val KEY_ENABLED = "auto_answer"
    private const val KEY_PUBLIC = "auto_answer_public"
    private const val REPLY_PREFIX = "BASTION: "
    /** Computed (not AI-generated) navigation replies. */
    const val NAV_PREFIX = "NAV: "
    private const val SENDER_COOLDOWN_MS = 20_000L
    /** At most this many radio messages per answer. */
    private const val MAX_PARTS = 4
    private const val PART_GAP_MS = 4_000L
    private const val ASK_IDLE_TIMEOUT_MS = 180_000L
    private const val NOT_COVERED = "Not covered by radio."
    private const val UNAVAILABLE_SUFFIX = "Too long to send safely. Get to someone with BASTION or medical help."
    private val QUESTION_WHITESPACE = Regex("\\s+")

    /** What a mesh message asks BASTION to do. */
    sealed class Command {
        data class Ask(val question: String) : Command()
        data class Locate(val target: String) : Command()
        /** "+Name lat,lon": save this pin on the map. Nothing is sent back. */
        data class AddPin(val name: String, val lat: Double, val lon: Double) : Command()
    }

    /**
     * The command in a mesh message, or null for ordinary chat. Only a leading
     * symbol counts: `?` requests a card, `@` locates a unit.
     */
    fun commandIn(text: String): Command? {
        val t = text.trim()
        return when {
            t.startsWith("?") -> t.drop(1).trim().trimEnd('?', ' ').takeIf { it.length >= 3 }?.let { Command.Ask(it) }
            t.startsWith("@") -> t.drop(1).trim().takeIf { it.length in 2..40 }?.let { Command.Locate(it) }
            t.startsWith("+") -> com.bastion.terminal.map.Pins.parse(t)?.let { (n, la, lo) -> Command.AddPin(n, la, lo) }
            else -> null
        }
    }

    /**
     * Channel names Meshtastic gives its **default** channel (the modem preset name). The
     * default channel is encrypted with a key everyone knows, so it is effectively public.
     * BASTION cannot see a channel's key — only its name — so a default name is treated as
     * public. (A private channel deliberately named like a preset would be misjudged as
     * public: the safe direction.)
     */
    private val PUBLIC_CHANNEL_NAMES = setOf(
        "longfast", "longslow", "longmoderate", "longturbo", "verylongslow", "mediumfast", "mediumslow",
        "shortfast", "shortslow", "shortturbo", "primary", "default", "",
    )

    fun isPublicChannel(name: String): Boolean = name.trim().lowercase() in PUBLIC_CHANNEL_NAMES

    /** Whether the owner allowed auto-answers on public (default-key) channels. Default: no. */
    fun publicAllowed(context: Context): Boolean =
        context.getSharedPreferences(PREFS, Context.MODE_PRIVATE).getBoolean(KEY_PUBLIC, false)

    fun setPublicAllowed(context: Context, on: Boolean) {
        context.getSharedPreferences(PREFS, Context.MODE_PRIVATE).edit().putBoolean(KEY_PUBLIC, on).apply()
    }

    private class Job(val msg: MeshMessage, val command: Command, val reply: Notification.Action, val actionNodeId: String?) {
        val budget = AutomaticTransmitBudget.Answer()
    }

    private val transmitBudget = AutomaticTransmitBudget()

    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.Default)
    private val queue = Channel<Job>(capacity = 3)
    private val lastBySender = HashMap<String, Long>()
    @Volatile private var started = false

    private val _status = MutableStateFlow("")
    /** Last thing the auto-responder did, in plain words (shown in the Mesh tab). */
    val status: StateFlow<String> = _status

    fun isEnabled(context: Context): Boolean =
        context.getSharedPreferences(PREFS, Context.MODE_PRIVATE).getBoolean(KEY_ENABLED, false)

    fun setEnabled(context: Context, on: Boolean) {
        context.getSharedPreferences(PREFS, Context.MODE_PRIVATE).edit().putBoolean(KEY_ENABLED, on).apply()
        _status.value = if (on) "Auto-answer on. Waiting for “?question” from an approved radio, or “@callsign” in a PKI direct message from an approved node." else ""
    }

    /** Called by the inbox for each **new** message when auto-answer is on. */
    fun offer(
        context: Context, msg: MeshMessage, reply: Notification.Action?,
        rawNodeId: String? = null, shortcutId: String? = null,
    ) {
        val command = commandIn(msg.text) ?: return
        val radios by lazy { ApprovedRadios.get(context) }
        val decision = MeshAuth.offer(
            command, msg.direct, isPublicChannel(msg.channel), rawNodeId, shortcutId,
            publicAllowed = { publicAllowed(context) },
            approvedName = { radios.isApproved(msg.sender) },
            approvedNode = { radios.isActionApproved(msg.sender, it) },
        )
        val actionNodeId = when (decision) {
            is MeshAuth.Offer.Allowed -> decision.actionNodeId
            is MeshAuth.Offer.NeedsApproval -> {
                radios.notePending(msg.sender, decision.nodeId)
                _status.value = if (decision.action) "This node ID is not approved for locate or pin commands."
                    else "This radio is not approved for card questions."
                return
            }
            MeshAuth.Offer.ChannelAction -> {
                _status.value = "Locate and pin commands require a direct message."
                return
            }
            MeshAuth.Offer.MissingNode -> {
                _status.value = "Locate and pin require a sender node ID."
                return
            }
            MeshAuth.Offer.UnauthenticatedAction -> {
                _status.value = "Locate and pin require a PKI-encrypted direct message."
                return
            }
            MeshAuth.Offer.PublicBroadcast -> {
                _status.value = "Auto-answer only replies on private channels and direct messages."
                return
            }
        }
        if (command is Command.AddPin) {
            // A pin needs no answer and no AI: save it and say so on the Mesh tab.
            com.bastion.terminal.map.Pins.get(context).add(command.name, command.lat, command.lon, msg.sender)
            _status.value = "Saved pin “${command.name}” from ${msg.sender}. It is on the Map."
            MeshDiagnostics.record(MeshEvent.PIN)
            MeshDiagnostics.detail(MeshEvent.PIN) { "sender=${msg.sender}" }
            return
        }
        if (reply == null) {
            _status.value = "Message from ${msg.sender}, but Meshtastic offered no reply action — not answered."
            return
        }
        val now = SystemClock.elapsedRealtime()
        val senderKey = actionNodeId ?: msg.sender.trim().uppercase().lowercase()
        synchronized(lastBySender) {
            val last = lastBySender[senderKey]
            if (last != null && now - last < SENDER_COOLDOWN_MS) {
                _status.value = "Skipped a message from ${msg.sender}: sent again within ${SENDER_COOLDOWN_MS / 1000} s."
                return
            }
            lastBySender[senderKey] = now
        }
        start(context.applicationContext)
        if (!queue.trySend(Job(msg, command, reply, actionNodeId)).isSuccess) {
            _status.value = "Busy: skipped a message from ${msg.sender} (queue full)."
        }
    }

    private fun start(app: Context) {
        if (started) return
        synchronized(this) {
            if (started) return
            started = true
        }
        scope.launch {
            for (job in queue) {
                runCatching { handle(app, job) }.onFailure {
                    MeshDiagnostics.record(MeshEvent.FAILURE)
                    MeshDiagnostics.detail(MeshEvent.FAILURE) { "sender=${job.msg.sender} cause=${it.javaClass.simpleName}" }
                    _status.value = "Could not answer ${job.msg.sender}: ${it.message ?: it.javaClass.simpleName}"
                }
            }
        }
    }

    private suspend fun handle(app: Context, job: Job) {
        when (val c = job.command) {
            is Command.Locate -> if (mayLocate(app, job)) locate(app, job, c.target)
            is Command.AddPin -> Unit // saved when it arrived
            is Command.Ask -> ask(app, job, c.question)
        }
    }

    private fun mayLocate(app: Context, job: Job): Boolean =
        ApprovedRadios.get(app).isActionApproved(job.msg.sender, job.actionNodeId)

    private fun sendAutomatic(app: Context, job: Job, text: String): Boolean {
        if (!transmitBudget.reserve(job.budget, SystemClock.elapsedRealtime())) {
            _status.value = "Automatic radio limit reached. Try again later."
            return false
        }
        MeshReply.send(app, job.reply, text)
        return true
    }

    /** `@callsign`: a computed position, measured from the asker's own position when known. */
    private suspend fun locate(app: Context, job: Job, target: String) {
        val who = job.msg.sender
        val contacts = LinkClient.get(app).contacts.value
        val asker = MeshAuth.exactContact(who, contacts.filter { it.hasPosition }) { it.callsign }
        val mine = LocationSource.get(app).fix.value
        // "@base" / "@hq" / "@bastion" = this phone, when it has a GPS fix.
        val self = mine?.let {
            TakContact(
                "BASTION-SELF", "BASTION (base, hq, you)", "a-f-G-U-C", it.lat, it.lon, null, null, null,
                if (it.time > 0) it.time else System.currentTimeMillis(),
            )
        }
        val from = asker?.let { Nav.Fix(it.lat, it.lon) } ?: mine
        val known = contacts.filterNot { it.uid == asker?.uid }
        val selfTarget = listOf("base", "hq", "bastion", "you").any { MeshAuth.sameName(it, target) }
        val to = if (selfTarget) self else MeshAuth.exactContact(target, known) { it.callsign }
        // "@gas", "@hospital": the nearest place of that kind on the offline maps — unless a unit goes by that name.
        val kind = Nav.placeKind(target)
        if (kind != null && to == null) {
            nearest(app, job, kind, from, if (asker != null) "you" else "BASTION")
            return
        }
        val body = if (to == null) "No position known for \"$target\"." else Nav.answer(
            to.callsign, listOf(to), from,
            if (asker != null) "you" else "BASTION", System.currentTimeMillis(),
        )
        // Plain ASCII for radio screens: the degree sign showed as "##" on the simulated node.
        val text = navigationReply(body)
        if (!sendAutomatic(app, job, text)) return
        MeshInbox.get(app).add(System.currentTimeMillis(), "BASTION NAV → $who", job.msg.channel, text)
        MeshDiagnostics.record(MeshEvent.POSITION, bytes = MeshBridge.byteLength(text))
        MeshDiagnostics.detail(MeshEvent.POSITION) { "sender=$who" }
        _status.value = "Sent $who a position for “$target”."
        // If an offline map covers both ends, follow with a walking route worked out from the
        // ground (computed like the bearing above — the AI model is not involved).
        val route = if (from != null && to?.hasPosition == true) {
            runCatching { com.bastion.terminal.map.MapPacks.get(app).routeBetween(from.lat, from.lon, to.lat, to.lon) }.getOrNull()
        } else null
        if (route != null && route.meters > 150) {
            val summary = "Route on foot: " + route.summary() + "."
            val legs = route.legs.mapIndexed { i, leg -> leg.text(i + 1) }
            val parts = routePackets(summary, legs)
            for (part in parts) {
                delay(PART_GAP_MS)
                if (!sendAutomatic(app, job, part)) return
                MeshInbox.get(app).add(System.currentTimeMillis(), "BASTION NAV → $who", job.msg.channel, part)
            }
            MeshDiagnostics.record(MeshEvent.ROUTE, count = parts.size, bytes = parts.sumOf(MeshBridge::byteLength))
            MeshDiagnostics.detail(MeshEvent.ROUTE) { "sender=$who" }
            _status.value = "Sent $who a position and a walking route for “$target”."
        }
    }

    private fun questionKey(question: String): String =
        question.lowercase().replace(QUESTION_WHITESPACE, " ").trim().trimEnd('?', ' ')

    private fun exactCards(key: String, cards: List<Card>): List<Card> =
        cards.filter { questionKey(it.title) == key }.ifEmpty {
            cards.filter { card -> card.asks.any { questionKey(it) == key } }
        }

    /** A card title from the menu can start with a navigation verb such as "Find". */
    internal fun navigationTarget(question: String, cards: List<Card>, direct: Boolean = false): String? =
        if (direct) Nav.targetOf(question)?.takeIf { exactCards(questionKey(question), cards).isEmpty() } else null

    internal sealed interface CardMatch {
        data class Found(val card: Card) : CardMatch
        data class Menu(val cards: List<Card>) : CardMatch
        data object NotCovered : CardMatch
    }

    /** The model can select a shortlist item. Its output is never used as reply text. */
    internal suspend fun matchCard(
        question: String,
        cards: List<Card>,
        model: suspend () -> LocalModel? = { null },
    ): CardMatch {
        val key = questionKey(question)
        if (key.isEmpty()) return CardMatch.NotCovered
        val exact = exactCards(key, cards)
        exact.singleOrNull()?.let { return CardMatch.Found(it) }

        val pool = exact.ifEmpty { cards }
        val shortlist = CardRouter.candidates(question, pool)
            .filter { CardRouter.subjectMatches(question, it) }
        shortlist.singleOrNull()?.let {
            if (CardRouter.subjectMatches(question, it, useListedQuestions = true) &&
                CardChoiceEvidence.supportsChoice(question, it, pool)) return CardMatch.Found(it)
        }

        val fallback = if (shortlist.size < 2) RadioCardFallback.shortlist(question, pool) else null
        val options = fallback?.cards ?: shortlist
        if (options.isEmpty()) return CardMatch.NotCovered
        val picked = try {
            model()?.let { local ->
                // Radio evidence is the title and listed questions. Body text and source quotes
                // can cross-reference a different card and must not authorize a radio answer.
                val choice = if (fallback == null) CardRouter.route(local, question, options, requireChoiceObject = true)
                    else CardRouter.pick(local, question, options, requireChoiceObject = true)
                choice?.takeIf { CardChoiceEvidence.supportsChoice(question, it, pool) }
            }
        } catch (cancelled: CancellationException) {
            throw cancelled
        } catch (_: Exception) {
            null
        }
        if (picked != null) return CardMatch.Found(picked)
        return menuFor(fallback?.menuCards ?: options)
    }

    /** The complete packets for a card question. */
    internal suspend fun answerFor(
        question: String,
        cards: List<Card>,
        model: suspend () -> LocalModel? = { null },
    ): List<String> = when (val match = matchCard(question, cards, model)) {
        is CardMatch.Found -> cardReply(match.card)
        is CardMatch.Menu -> listOf(menuText(match.cards))
        CardMatch.NotCovered -> listOf(REPLY_PREFIX + NOT_COVERED)
    }

    private fun prefix(part: Int, total: Int): String =
        if (total == 1) REPLY_PREFIX else "BASTION $part/$total: "

    private fun menuText(cards: List<Card>): String =
        REPLY_PREFIX + "Not sure which. Send one: " + cards.joinToString(" / ") { "?${it.title}" }

    private fun menuFor(cards: List<Card>): CardMatch {
        val top = cards.take(3)
        for (count in top.size downTo 1) {
            val choices = top.take(count)
            if (MeshBridge.byteLength(menuText(choices)) <= MeshBridge.MAX_BYTES) return CardMatch.Menu(choices)
        }
        return CardMatch.NotCovered
    }

    private fun cardReply(card: Card): List<String> {
        MeshReply.cardBody(card)?.let { body ->
            MeshBridge.split(body, MAX_PARTS, ::prefix)?.let { return it }
        }
        val unavailable = "Not available by radio: ${card.title}. $UNAVAILABLE_SUFFIX"
        return MeshBridge.split(unavailable, MAX_PARTS, ::prefix)
            ?: listOf(REPLY_PREFIX + "Not available by radio. $UNAVAILABLE_SUFFIX")
    }

    private suspend fun ask(app: Context, job: Job, question: String) {
        val who = job.msg.sender
        val cards = CardStore.get(app)
        navigationTarget(question, cards, direct = mayLocate(app, job))?.let { return locate(app, job, it) }
        val parts = answerFor(question, cards) {
            val session = AskSession.get(app)
            withTimeoutOrNull(ASK_IDLE_TIMEOUT_MS) {
                while (session.generating) delay(1_000)
                val model = LocalAi.get(app).obtain() ?: return@withTimeoutOrNull null
                while (session.generating) delay(1_000)
                model
            }
        }
        for ((i, text) in parts.withIndex()) {
            if (i > 0) delay(PART_GAP_MS)
            if (!sendAutomatic(app, job, text)) return
            MeshInbox.get(app).add(System.currentTimeMillis(), "BASTION CARD → $who", job.msg.channel, text)
        }
        MeshDiagnostics.record(MeshEvent.CARD, count = parts.size, bytes = parts.sumOf(MeshBridge::byteLength))
        MeshDiagnostics.detail(MeshEvent.CARD) { "sender=$who" }
        _status.value = "Answered $who" + if (parts.size > 1) " in ${parts.size} messages." else "."
    }

    /** Answers "@gas": the nearest places of one kind, then a walking route to the first if the maps can work one out. */
    private suspend fun nearest(app: Context, job: Job, kind: String, from: Nav.Fix?, fromName: String) {
        val who = job.msg.sender
        val maps = com.bastion.terminal.map.MapPacks.get(app)
        val found = if (from == null) emptyList() else runCatching { maps.nearest(from.lat, from.lon, kind, 2) }.getOrDefault(emptyList())
        val body = when {
            from == null -> "I have no position for you or for BASTION, so I cannot find the nearest ${kind.lowercase()}."
            maps.packs.value.none { p -> p.layers.any { it.point } } -> "My maps have no places on them."
            else -> Nav.placeAnswer(
                kind,
                found.map { p ->
                    Nav.NearPlace(
                        p.name, p.meters, Nav.bearingDeg(from.lat, from.lon, p.lat, p.lon),
                        Regex("\\+?[0-9][0-9 ()-]{6,}").find(p.detail)?.value?.trim(),
                    )
                },
                fromName, maps.packs.value.lastOrNull { p -> p.layers.any { it.point } }?.built.orEmpty(),
            )
        }
        val text = navigationReply(body)
        if (!sendAutomatic(app, job, text)) return
        MeshInbox.get(app).add(System.currentTimeMillis(), "BASTION NAV → $who", job.msg.channel, text)
        MeshDiagnostics.record(MeshEvent.NEAREST, count = found.size, bytes = MeshBridge.byteLength(text))
        MeshDiagnostics.detail(MeshEvent.NEAREST) { "sender=$who" }
        _status.value = "Sent $who the nearest ${kind.lowercase()}."
        val to = found.firstOrNull() ?: return
        val route = runCatching { maps.routeBetween(from!!.lat, from.lon, to.lat, to.lon) }.getOrNull() ?: return
        if (route.meters <= 150) return
        val summary = "Route on foot to ${to.name}: " + route.summary() + "."
        val legs = route.legs.mapIndexed { i, leg -> leg.text(i + 1) }
        val parts = routePackets(summary, legs)
        for (part in parts) {
            delay(PART_GAP_MS)
            if (!sendAutomatic(app, job, part)) return
            MeshInbox.get(app).add(System.currentTimeMillis(), "BASTION NAV → $who", job.msg.channel, part)
        }
        MeshDiagnostics.record(MeshEvent.ROUTE, count = parts.size, bytes = parts.sumOf(MeshBridge::byteLength))
        MeshDiagnostics.detail(MeshEvent.ROUTE) { "sender=$who" }
    }

    private fun navigationReply(body: String): String {
        val message = NAV_PREFIX + body.replace("°", " deg")
        return message.takeIf { MeshBridge.byteLength(it) <= MeshBridge.MAX_BYTES }
            ?: (NAV_PREFIX + "Details too long for radio.")
    }

    private fun routePackets(summary: String, legs: List<String>): List<String> =
        MeshBridge.splitForNavigation(summary.replace("°", " deg"), legs.map { it.replace("°", " deg") })

}
