package com.bastion.terminal.mesh

import com.bastion.terminal.ai.Card
import com.bastion.terminal.ai.CardChoiceEvidence
import com.bastion.terminal.ai.CardRouter
import com.bastion.terminal.ai.Grounding

internal object RadioCardFallback {
    private const val MAX_CHOICES = 5
    private const val MIN_MENU_SCORE = 5.0
    private const val MENU_SCORE_FRACTION = 0.35
    data class Shortlist(val cards: List<Card>, val menuCards: List<Card>)

    fun shortlist(question: String, cards: List<Card>): Shortlist {
        val terms = Grounding.keyTerms(CardChoiceEvidence.expand(question))
        val ranked = CardRouter.rankedCandidates(terms, cards, MAX_CHOICES, useListedQuestions = true)
        val bestScore = ranked.firstOrNull()?.score ?: 0.0
        val menu = if (bestScore >= MIN_MENU_SCORE) {
            ranked.takeWhile { it.score >= bestScore * MENU_SCORE_FRACTION }.map { it.card }
        } else emptyList()
        val choices = ranked.ifEmpty { CardRouter.rankedCandidates(terms, cards, MAX_CHOICES) }
        return Shortlist(choices.map { it.card }, menu)
    }
}
