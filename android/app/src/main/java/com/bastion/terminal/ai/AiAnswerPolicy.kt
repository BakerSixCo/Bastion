package com.bastion.terminal.ai

import com.bastion.terminal.BuildConfig

/**
 * Whether Ask may show an AI-written answer (CLAUDE.md "Checked answers", card-first architecture, 2026-11-29).
 *
 * Blind reviews measured every on-phone model at 49-61% wrong among shown answers, so release builds never show
 * AI-written text: Ask shows a verified card when one matches, and otherwise the sources to read. Debug builds keep
 * the checked-answer path for evals. Found missing in code by the 2026-11-30 design audit
 * (`docs/design-audit-2026-11-30.md`, item 1); `AiAnswerGateTest` guards it.
 */
internal object AiAnswerPolicy {
    /** True only in debug builds. Release builds are fail-closed: verified cards or nothing. */
    val generationAllowed: Boolean get() = BuildConfig.DEBUG

    /**
     * Whether BASTION may import, load or call the on-phone chat model (LiteRT-LM `.litertlm`) at all. Owner
     * 2026-12-07, "Take it out" (`docs/kb-research/ai-role-trinity-2026-12-07/consensus.md`): it has no measured safe
     * role, so release builds never touch it; debug builds keep it for evals. Radio auto-answer never uses it in any
     * build. Speech (Vosk, offline TTS) is not this model. `AiAnswerGateTest` guards every path to the model.
     */
    val chatModelAllowed: Boolean get() = BuildConfig.DEBUG

    /** Shown in release builds when no verified card matches the question. */
    const val NOT_VERIFIED = "No verified answer for this yet. Read the sources below."

    /** Release builds' honest model state (Settings, setup guide). */
    const val NO_CHAT_MODEL = "This build has no chat model; answers come from your library's own text."
}
