package com.bastion.terminal.mesh

import com.bastion.terminal.ai.Card
import com.bastion.terminal.ai.CardChoiceEvidence
import com.bastion.terminal.ai.CardRouter
import com.bastion.terminal.ai.Grounding

/**
 * The code-only menu when the subject-checked shortlist has fewer than 2 cards: the top cards by title and asked
 * wording, close to the best, only when the best scores at least [MIN_MENU_SCORE]. No model picks from it (owner
 * 2026-12-07); the asker picks by sending a title back.
 */
internal object RadioCardFallback {
    private const val MAX_CHOICES = 5
    private const val MIN_MENU_SCORE = 5.0
    private const val MENU_SCORE_FRACTION = 0.35

    fun menu(question: String, cards: List<Card>): List<Card> {
        val terms = Grounding.keyTerms(CardChoiceEvidence.expand(question))
        val ranked = CardRouter.rankedCandidates(terms, cards, MAX_CHOICES, useListedQuestions = true)
        val bestScore = ranked.firstOrNull()?.score ?: return emptyList()
        if (bestScore < MIN_MENU_SCORE) return emptyList()
        return ranked.takeWhile { it.score >= bestScore * MENU_SCORE_FRACTION }.map { it.card }
    }
}
