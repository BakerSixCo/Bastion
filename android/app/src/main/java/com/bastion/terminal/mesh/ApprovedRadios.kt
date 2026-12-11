package com.bastion.terminal.mesh

import android.app.Application
import android.content.Context
import android.util.Log
import com.bastion.terminal.security.DataKey
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import org.json.JSONArray
import org.json.JSONObject
import java.io.File

/** Names retain card approval. A separately approved node ID authorizes DM actions, only with the PKI shortcut (MeshAuth). */
class ApprovedRadios private constructor(private val app: Application) {
    data class Candidate(val name: String, val nodeId: String?)

    private val key = DataKey.get(app)
    private val file = File(app.filesDir, "approved-radios.json.enc")
    private val _approved = MutableStateFlow<List<String>>(emptyList())
    val approved: StateFlow<List<String>> = _approved
    private val _actionNodes = MutableStateFlow<Map<String, String>>(emptyMap())
    val actionNodes: StateFlow<Map<String, String>> = _actionNodes
    private val _pending = MutableStateFlow<List<Candidate>>(emptyList())
    val pending: StateFlow<List<Candidate>> = _pending

    // Initialization, approvals and removals go through the same queue, in call order.
    init { enqueue { load() } }

    fun isApproved(name: String): Boolean = _approved.value.any { MeshAuth.sameName(it, name) }

    fun isActionApproved(name: String, nodeId: String?): Boolean =
        MeshAuth.nodeId(nodeId)?.let { _actionNodes.value[it] }?.let { MeshAuth.sameName(it, name) } == true

    fun approve(name: String, nodeId: String? = null) {
        val n = name.trim()
        if (n.isEmpty()) return
        val id = MeshAuth.nodeId(nodeId)
        enqueue {
            load()
            val names = (_approved.value.filterNot { MeshAuth.sameName(it, n) } + n).sortedBy { it.lowercase() }
            val nodes = if (id == null) _actionNodes.value else _actionNodes.value + (id to n)
            save(names, nodes)
            synchronized(this) {
                _pending.value = _pending.value.filterNot {
                    MeshAuth.sameName(it.name, n) && (it.nodeId == null || it.nodeId == id)
                }
            }
        }
    }

    fun remove(name: String) {
        enqueue {
            load()
            val names = _approved.value.filterNot { MeshAuth.sameName(it, name) }
            val nodes = _actionNodes.value.filterValues { !MeshAuth.sameName(it, name) }
            save(names, nodes)
        }
    }

    /**
     * Off the main thread only: waits until the approvals queued before this call are loaded or saved, so a question
     * that arrives just after BASTION starts is checked against the real list, not the empty one (Claude 12-10).
     */
    internal fun awaitQueued(timeoutMs: Long = 5_000) {
        runCatching { DataKey.smallStoreIo.submit {}.get(timeoutMs, java.util.concurrent.TimeUnit.MILLISECONDS) }
    }

    private fun enqueue(block: () -> Unit) = DataKey.smallStoreIo.execute {
        runCatching(block).onFailure { Log.w("ApprovedRadios", "Could not read or save radio approvals") }
    }

    private var loaded = false

    private fun load() = key.access {
        if (loaded) return@access
        val prefs = app.getSharedPreferences(LEGACY_PREFS, Context.MODE_PRIVATE)
        val legacy = prefs.all
        if (file.isFile) {
            val json = JSONObject(key.read(file, PURPOSE).decodeToString())
            val names = json.getJSONArray("names")
            val nodes = json.getJSONObject("nodes")
            _approved.value = List(names.length(), names::getString)
            _actionNodes.value = nodes.keys().asSequence().associateWith(nodes::getString)
        } else if (legacy.isNotEmpty()) {
            val names = prefs.getStringSet("names", emptySet()).orEmpty().sorted()
            val nodes = legacy.mapNotNull { (name, value) ->
                val id = MeshAuth.nodeId(name.removePrefix(NODE_PREFIX))
                if (name.startsWith(NODE_PREFIX) && id != null && value is String) id to value else null
            }.toMap()
            save(names, nodes)
        }
        if (legacy.isNotEmpty()) check(app.deleteSharedPreferences(LEGACY_PREFS))
        loaded = true
    }

    private fun save(names: List<String>, nodes: Map<String, String>) {
        val json = JSONObject().put("names", JSONArray(names)).put("nodes", JSONObject(nodes))
        key.write(file, PURPOSE, json.toString().encodeToByteArray())
        _approved.value = names
        _actionNodes.value = nodes
    }

    @Synchronized
    fun notePending(name: String, nodeId: String? = null) {
        val n = name.trim()
        val id = MeshAuth.nodeId(nodeId)
        if (n.isEmpty() || (if (id == null) isApproved(n) else isActionApproved(n, id))) return
        if (_pending.value.any { MeshAuth.sameName(it.name, n) && it.nodeId == id }) return
        _pending.value = (_pending.value + Candidate(n, id)).takeLast(10)
    }

    companion object {
        private const val LEGACY_PREFS = "mesh_approved"
        private const val PURPOSE = "approved radios"
        private const val NODE_PREFIX = "node:"
        @Volatile private var inst: ApprovedRadios? = null
        fun get(context: Context): ApprovedRadios =
            inst ?: synchronized(this) {
                inst ?: ApprovedRadios(context.applicationContext as Application).also { inst = it }
            }
    }
}
