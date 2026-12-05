package com.bastion.terminal.mesh

import android.content.Context
import androidx.core.content.edit
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow

/** Names retain card approval. A separately approved node ID authorizes DM actions, only with the PKI shortcut (MeshAuth). */
class ApprovedRadios private constructor(app: Context) {
    data class Candidate(val name: String, val nodeId: String?)

    private val prefs = app.getSharedPreferences("mesh_approved", Context.MODE_PRIVATE)
    private val _approved = MutableStateFlow(prefs.getStringSet(KEY, emptySet()).orEmpty().sorted())
    val approved: StateFlow<List<String>> = _approved
    private val _actionNodes = MutableStateFlow(prefs.all.mapNotNull { (key, value) ->
        val id = MeshAuth.nodeId(key.removePrefix(NODE_PREFIX))
        if (key.startsWith(NODE_PREFIX) && id != null && value is String) id to value else null
    }.toMap())
    val actionNodes: StateFlow<Map<String, String>> = _actionNodes
    private val _pending = MutableStateFlow<List<Candidate>>(emptyList())
    val pending: StateFlow<List<Candidate>> = _pending

    fun isApproved(name: String): Boolean = _approved.value.any { MeshAuth.sameName(it, name) }

    fun isActionApproved(name: String, nodeId: String?): Boolean =
        MeshAuth.nodeId(nodeId)?.let { _actionNodes.value[it] }?.let { MeshAuth.sameName(it, name) } == true

    @Synchronized
    fun approve(name: String, nodeId: String? = null) {
        val n = name.trim()
        if (n.isEmpty()) return
        val id = MeshAuth.nodeId(nodeId)
        val names = (_approved.value.filterNot { MeshAuth.sameName(it, n) } + n).sortedBy { it.lowercase() }
        prefs.edit {
            putStringSet(KEY, names.toSet())
            if (id != null) putString(NODE_PREFIX + id, n)
        }
        _approved.value = names
        if (id != null) _actionNodes.value = _actionNodes.value + (id to n)
        _pending.value = _pending.value.filterNot { MeshAuth.sameName(it.name, n) && (it.nodeId == null || it.nodeId == id) }
    }

    @Synchronized
    fun remove(name: String) {
        val names = _approved.value.filterNot { MeshAuth.sameName(it, name) }
        val removed = _actionNodes.value.filterValues { MeshAuth.sameName(it, name) }.keys
        prefs.edit {
            putStringSet(KEY, names.toSet())
            removed.forEach { remove(NODE_PREFIX + it) }
        }
        _approved.value = names
        _actionNodes.value = _actionNodes.value - removed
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
        private const val KEY = "names"
        private const val NODE_PREFIX = "node:"
        @Volatile private var inst: ApprovedRadios? = null
        fun get(context: Context): ApprovedRadios =
            inst ?: synchronized(this) { inst ?: ApprovedRadios(context.applicationContext).also { inst = it } }
    }
}
