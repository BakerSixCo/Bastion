package com.bastion.terminal.data

import com.bastion.terminal.ai.SourceTier
import org.json.JSONObject

/**
 * Superseded editions the kit retires (library rebuild step 5; the owner's library method, docs/library-method.md:
 * only superseded editions of the same publication leave the library). tools/kb-research/phone_kit.py writes
 * `docs/retired.json` with each one's SHA-256. BASTION removes a library document with that hash only when it came
 * from a docs folder: a note or a document the user imported is never touched, whatever its hash.
 */
internal object KitRetired {
    const val FILE = "retired.json"
    private val SHA256 = Regex("[0-9a-f]{64}")

    /** The listed hashes; an entry without a well-formed SHA-256 is ignored, never guessed. */
    fun parse(json: String): Set<String> {
        val list = JSONObject(json).optJSONArray("retired") ?: return emptySet()
        return (0 until list.length()).mapNotNullTo(HashSet()) { i ->
            list.optJSONObject(i)?.optString("sha256")?.trim()?.lowercase()?.takeIf { SHA256.matches(it) }
        }
    }

    /** True only for documents the kit put in a docs folder (plain or reference). */
    fun fromKit(provenance: String): Boolean =
        provenance.startsWith(LibraryStore.DOCS_PROVENANCE) || provenance.startsWith(SourceTier.REFERENCE_DOCS_PROVENANCE)
}
