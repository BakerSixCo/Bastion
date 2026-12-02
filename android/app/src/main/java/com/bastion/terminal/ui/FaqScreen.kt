package com.bastion.terminal.ui

import androidx.activity.compose.BackHandler
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.imePadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.wrapContentHeight
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material3.Card
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.semantics.stateDescription
import androidx.compose.ui.unit.dp
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

/** Settings → Questions and answers: BASTION's FAQ, searchable, each answer opened by a tap. Works offline. */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun FaqScreen(onClose: () -> Unit) {
    val ctx = LocalContext.current
    BackHandler(onBack = onClose)
    var sections by remember { mutableStateOf<List<Faq.Section>>(emptyList()) }
    LaunchedEffect(Unit) {
        sections = withContext(Dispatchers.IO) {
            runCatching { ctx.assets.open(Faq.ASSET).bufferedReader().use { Faq.parse(it.readText()) } }.getOrDefault(emptyList())
        }
    }
    var query by rememberSaveable { mutableStateOf("") }
    val open = remember { mutableStateListOf<String>() }
    val shown = Faq.filter(sections, query)

    Scaffold(topBar = {
        TopAppBar(
            title = { Text("Questions and answers", Modifier.semantics { heading() }) },
            navigationIcon = {
                IconButton(onClick = onClose) { Icon(Icons.AutoMirrored.Filled.ArrowBack, contentDescription = "Back") }
            },
        )
    }) { pad ->
        LazyColumn(
            Modifier.padding(pad).fillMaxSize().imePadding().padding(horizontal = 16.dp),
            verticalArrangement = Arrangement.spacedBy(8.dp),
        ) {
            item {
                OutlinedTextField(query, { query = it }, label = { Text("Search the questions") },
                    singleLine = true, modifier = Modifier.fillMaxWidth().padding(top = 8.dp))
            }
            if (sections.isNotEmpty() && shown.isEmpty()) item { Text("No question matches “$query”.") }
            for (s in shown) {
                item(key = "s:" + s.title) {
                    Text(s.title, style = MaterialTheme.typography.titleMedium,
                        modifier = Modifier.padding(top = 12.dp).semantics { heading() })
                }
                items(s.items, key = { "q:" + it.question }) { item ->
                    // A search opens every match; otherwise a tap opens or closes one answer.
                    val expanded = query.isNotBlank() || item.question in open
                    Card(Modifier.fillMaxWidth()) {
                        Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                            Text(
                                item.question,
                                style = MaterialTheme.typography.titleSmall,
                                // 48 dp tap height, text centred in it (no gap above the answer).
                                modifier = Modifier.fillMaxWidth().heightIn(min = 48.dp).wrapContentHeight(Alignment.CenterVertically)
                                    .clickable(role = Role.Button, onClickLabel = if (expanded) "Hide answer" else "Show answer") {
                                        if (item.question in open) open.remove(item.question) else open.add(item.question)
                                    }
                                    .semantics { stateDescription = if (expanded) "Answer shown" else "Answer hidden" },
                            )
                            if (expanded) item.answer.forEach { Text(it, style = MaterialTheme.typography.bodyMedium) }
                        }
                    }
                }
            }
            item { androidx.compose.foundation.layout.Spacer(Modifier.heightIn(min = 24.dp)) }
        }
    }
}
