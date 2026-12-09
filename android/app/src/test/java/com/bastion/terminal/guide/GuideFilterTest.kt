package com.bastion.terminal.guide

import org.json.JSONArray
import org.json.JSONObject
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

/**
 * The phone's topic filter must list what the PC filter lists (guides_build.py's golden file: guide_test.py variant
 * "common" on the tuning questions, their paraphrases and a few typed checks): the same terms, the same pages in the
 * same order, and the same words no guide holds.
 */
class GuideFilterTest {
    private val golden = json("/guides-filter-golden.json")
    private val goldenWords = json("/guides-filter-golden-words.json")

    private fun json(name: String) = JSONObject(requireNotNull(javaClass.getResourceAsStream(name)).bufferedReader().use { it.readText() })
    private val guides = GuideStore.parse(asset().readText())

    @Test
    fun functionWordsAndLimitAreThePcFilters() {
        assertEquals(strings(golden.getJSONArray("functionWords")).toSet(), GuideFilter.FUNCTION_WORDS)
        assertEquals(golden.getInt("limit"), GuideFilter.LIMIT)
    }

    @Test
    fun everyGoldenCaseListsTheSamePagesInTheSameOrder() {
        val cases = golden.getJSONArray("cases")
        assertTrue("the golden file has its cases", cases.length() > 500)
        val wrong = ArrayList<String>()
        for (i in 0 until cases.length()) {
            val c = cases.getJSONObject(i)
            val q = c.getString("q")
            val r = guides.filter.filter(q)
            val want = Triple(strings(c.getJSONArray("terms")), strings(c.getJSONArray("pages")), strings(c.getJSONArray("unknown")))
            val got = Triple(r.terms, r.hits.map { it.id }, r.unknown)
            if (got != want) wrong += "\"$q\": want $want, got $got"
        }
        assertEquals("cases that differ from the PC filter", emptyList<String>(), wrong)
    }

    /** The Snowball filter (the tag search's terms) lists what guide_v2.py lists (guide-challenge-1's frozen code). */
    @Test
    fun everyWordsGoldenCaseListsWhatGuideV2Lists() {
        val cases = goldenWords.getJSONArray("cases")
        assertTrue("the golden file has its cases", cases.length() > 500)
        val s = GuideFilter.Stemmer.SNOWBALL
        val snowballFilter = GuideFilter(guides.pages.map { GuideFilter.Doc(it.id, it.filterWords(s)) }, stemmer = s)
        val wrong = ArrayList<String>()
        for (i in 0 until cases.length()) {
            val c = cases.getJSONObject(i)
            val q = c.getString("q")
            val r = snowballFilter.filter(q)
            val want = Triple(strings(c.getJSONArray("terms")), strings(c.getJSONArray("pages")), strings(c.getJSONArray("unknown")))
            val got = Triple(r.terms, r.hits.map { it.id }, r.unknown)
            if (got != want) wrong += "\"$q\": want $want, got $got"
        }
        assertEquals("cases that differ from guide_v2.py", emptyList<String>(), wrong)
    }

    @Test
    fun snowballStemsLikeThePcPackage() {
        // Expected stems from the PC's Python snowballstemmer 3.0.1 (guide_v2.py), the same Snowball source.
        val cases = mapOf(
            "burns" to "burn", "bleeding" to "bleed", "snake" to "snake", "snakes" to "snake", "injuries" to "injuri",
            "agreed" to "agre", "rabies" to "rabi", "doses" to "dose", "dehydrated" to "dehydr",
            "dehydration" to "dehydr", "buddy" to "buddi", "rattlesnakes" to "rattlesnak", "bitten" to "bitten",
        )
        cases.forEach { (word, stem) -> assertEquals(word, stem, GuideFilter.snowball(word)) }
    }

    @Test
    fun anUncoveredTopicListsNothingButACoveredSubjectStillLists() {
        // guide-tuned-1: "signs" is on a fifth of the pages or more, so it no longer lists pages by itself.
        val malaria = guides.filter.filter("what are the signs of malaria")
        assertEquals(emptyList<String>(), malaria.hits.map { it.id })
        assertEquals(listOf("malaria"), malaria.unknownWords)
        // An uncovered qualifier on a covered subject still finds the subject's page.
        val warfarin = guides.filter.filter("snake bite while on warfarin")
        assertEquals("cdc-niosh-venomous-snakes", warfarin.hits.first().id)
        assertEquals(listOf("warfarin"), warfarin.unknownWords)
    }

    @Test
    fun resultsNameTheUsersOwnWords() {
        val r = guides.filter.filter("Rattlesnakes bit my buddy")
        assertEquals(listOf("rattlesnak", "bit", "buddy"), r.terms)
        assertEquals("the user's words, not the stems", listOf("buddy"), r.unknownWords)
        val first = r.hits.first()
        assertEquals("cdc-niosh-venomous-snakes", first.id)
        assertTrue(first.words.toString(), "rattlesnakes" in first.words && first.terms.all { it in setOf("rattlesnak", "bit") })
    }

    @Test
    fun tokensFoldCaseApostrophesAndPossessives() {
        assertEquals(listOf("the", "dog", "bite", "don", "t"), GuideFilter.tokens("The DOG’S bite don’t"))
        assertEquals(listOf("dog", "bite", "don", "t"), GuideFilter.tokens("dog’s bite, don’t"))
        assertEquals("an 's before a letter is not a possessive", listOf("it", "sa"), GuideFilter.tokens("it'sa"))
        assertEquals("numbers are words; underscores split", listOf("ki", "130", "mg", "½"), GuideFilter.tokens("KI_130 mg ½"))
        assertEquals(listOf("treat", "burn"), GuideFilter.termsOf("How do I treat burns?"))
        assertEquals("function words and one letter are never terms", emptyList<String>(), GuideFilter.termsOf("what is a it of x"))
    }

    @Test
    fun stemsLikeMatcherPy() {
        val cases = mapOf(
            "burns" to "burn", "bleeding" to "bleed", "stopped" to "stop", "bitten" to "bitten", "snake" to "snak",
            "snakes" to "snak", "injuries" to "injury", "ties" to "tie", "glasses" to "glass", "boxes" to "box",
            "watches" to "watch", "freed" to "freed", "agreed" to "agreed", "rabies" to "raby", "is" to "is",
            "bus" to "bus", "dose" to "dos", "doses" to "dos", "falling" to "fall", "hissing" to "hiss",
        )
        cases.forEach { (word, stem) -> assertEquals(word, stem, GuideFilter.stem(word)) }
    }

    private fun strings(a: JSONArray) = (0 until a.length()).map { a.getString(it) }

    companion object {
        fun asset(): File = sequenceOf(
            File("src/main/assets/knowledge/guides.json"),
            File("app/src/main/assets/knowledge/guides.json"),
        ).first { it.isFile }
    }
}
