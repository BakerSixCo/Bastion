package com.bastion.terminal.ui

import android.content.Intent
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableLongStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.bastion.terminal.link.LinkClient
import com.bastion.terminal.nav.LocationSource
import kotlinx.coroutines.delay

private const val ATAK = "com.atakmap.app.civ"

/**
 * TAK team alerts and CASEVAC requests at the top of Home (owner 12-01, "It's all": bring in what ATAK shows, act on
 * it in ATAK). Red, with who, how far and which way from you (computed), and when it was heard. "Open ATAK" is where
 * the alert is answered or cancelled; "Hide here" only hides the banner on this phone.
 */
@OptIn(ExperimentalLayoutApi::class)
@Composable
fun TeamAlertBanner(modifier: Modifier = Modifier, onOpenMap: () -> Unit = {}) {
    val ctx = LocalContext.current
    val link = remember { LinkClient.get(ctx) }
    val alerts by link.alerts.collectAsState()
    val casevacs by link.casevacs.collectAsState()
    val gps by remember { LocationSource.get(ctx) }.reading.collectAsState()
    val fix = gps.fix
    var now by remember { mutableLongStateOf(System.currentTimeMillis()) }
    LaunchedEffect(Unit) { while (true) { delay(15_000); now = System.currentTimeMillis() } }
    val shownAlerts = alerts.filterNot { it.dismissed }
    val shownCasevacs = casevacs.filterNot { it.dismissed }
    if (shownAlerts.isEmpty() && shownCasevacs.isEmpty()) return
    val atak = remember { ctx.packageManager.getLaunchIntentForPackage(ATAK) }
    val openAtak: (() -> Unit)? = atak?.let { i -> { runCatching { ctx.startActivity(Intent(i).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) } } }

    Column(modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(8.dp)) {
        shownAlerts.forEach { a ->
            AlertCard(TeamAlertText.alertTitle(a), TeamAlertText.alertDetail(a, fix, now), null, openAtak, onOpenMap) {
                link.dismissAlert(a.alert.uid)
            }
        }
        shownCasevacs.forEach { c ->
            var open by remember(c.casevac.uid) { mutableStateOf(false) }
            AlertCard(
                TeamAlertText.casevacTitle(c), TeamAlertText.casevacDetail(c, fix, now),
                TeamAlertText.casevacBody(c, open),
                openAtak, onOpenMap,
                onShowMore = if (c.casevac.fields.isEmpty()) null else { { open = !open } },
                moreLabel = if (open) "Hide 9-line" else "Read 9-line",
            ) { link.dismissCasevac(c.casevac.uid) }
        }
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun AlertCard(
    title: String, detail: String, body: String?, openAtak: (() -> Unit)?, onOpenMap: () -> Unit,
    onShowMore: (() -> Unit)? = null, moreLabel: String = "", onHide: () -> Unit,
) {
    Card(
        Modifier.fillMaxWidth(),
        colors = CardDefaults.cardColors(containerColor = EmergencyRed, contentColor = Color.White),
    ) {
        Column(Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
            Text(title, style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold,
                modifier = Modifier.semantics { heading(); liveRegion = LiveRegionMode.Assertive })
            Text(detail, style = MaterialTheme.typography.bodyLarge)
            body?.let { Text(it, style = MaterialTheme.typography.bodyMedium) }
            Text(TeamAlertText.act(openAtak != null), style = MaterialTheme.typography.bodySmall)
            val light = ButtonDefaults.buttonColors(containerColor = Color.White, contentColor = EmergencyRed)
            val outline = ButtonDefaults.outlinedButtonColors(contentColor = Color.White)
            val edge = androidx.compose.foundation.BorderStroke(1.dp, Color.White)
            FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                if (openAtak != null) Button(onClick = openAtak, colors = light, modifier = Modifier.heightIn(min = 48.dp)) { Text("Open ATAK") }
                onShowMore?.let { OutlinedButton(onClick = it, colors = outline, border = edge, modifier = Modifier.heightIn(min = 48.dp)) { Text(moreLabel) } }
                OutlinedButton(onClick = onOpenMap, colors = outline, border = edge, modifier = Modifier.heightIn(min = 48.dp)) { Text("Map") }
                OutlinedButton(onClick = onHide, colors = outline, border = edge, modifier = Modifier.heightIn(min = 48.dp)) { Text("Hide here") }
            }
        }
    }
}
