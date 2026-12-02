package com.bastion.terminal.ui

/**
 * BASTION's questions and answers (owner 12-01: "We need a FAQ"). One source, `assets/help/faq.md` (a copy at
 * docs/FAQ.md is kept identical by FaqTest): `# Section`, `## Question`, then answer paragraphs. Pure, JVM-tested.
 */
object Faq {
    data class Item(val question: String, val answer: List<String>)
    data class Section(val title: String, val items: List<Item>)

    const val ASSET = "help/faq.md"

    fun parse(text: String): List<Section> {
        val sections = ArrayList<Section>()
        var title: String? = null
        var items = ArrayList<Item>()
        var question: String? = null
        var answer = ArrayList<String>()
        fun closeItem() {
            question?.let { items += Item(it, answer.toList()) }
            question = null
            answer = ArrayList()
        }
        fun closeSection() {
            closeItem()
            title?.let { if (items.isNotEmpty()) sections += Section(it, items.toList()) }
            items = ArrayList()
        }
        for (raw in text.lines()) {
            val line = raw.trimEnd()
            when {
                line.startsWith("## ") -> { closeItem(); question = line.removePrefix("## ").trim() }
                line.startsWith("# ") -> { closeSection(); title = line.removePrefix("# ").trim() }
                line.isBlank() -> {}
                question != null -> answer += line.trim()
            }
        }
        closeSection()
        return sections
    }

    /** Items whose question or answer holds every word of [query] (any case); all of them when it is blank. */
    fun filter(sections: List<Section>, query: String): List<Section> {
        val words = query.lowercase().split(Regex("\\W+")).filter { it.isNotBlank() }
        if (words.isEmpty()) return sections
        return sections.mapNotNull { s ->
            val hits = s.items.filter { item ->
                val hay = (item.question + " " + item.answer.joinToString(" ")).lowercase()
                words.all { it in hay }
            }
            if (hits.isEmpty()) null else Section(s.title, hits)
        }
    }
}
