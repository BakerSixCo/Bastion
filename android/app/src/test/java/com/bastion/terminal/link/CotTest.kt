package com.bastion.terminal.link

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class CotTest {
    // Captured from Meshtastic's local TAK server (simulated node), 2026-11-22.
    private val contact = "<event version='2.0' uid='MESHTASTIC-CC00000B' type='a-f-G-U-C' time='2026-11-22T19:03:00.898Z' " +
        "start='2026-11-22T19:03:00.898Z' stale='2026-11-22T19:18:00.898Z' how='m-g'><point lat='39.7672448' " +
        "lon='-104.988672' hae='9999999.0' ce='9999999.0' le='9999999.0'/><detail><contact endpoint='*:-1:stcp' " +
        "callsign='SIMB - BASTION Sim B'/><uid Droid='SIMB - BASTION Sim B'/><__group role='Team Member' name='Green'/>" +
        "<status battery='100'/><track course='0.0' speed='0.0'/></detail></event>"

    @Test
    fun parse_contactFromMeshNode() {
        val c = (Cot.parse(contact, now = 5L) as Cot.Event.Contact).contact
        assertEquals("MESHTASTIC-CC00000B", c.uid)
        assertEquals("SIMB - BASTION Sim B", c.callsign)
        assertEquals(39.7672448, c.lat, 1e-9)
        assertEquals(-104.988672, c.lon, 1e-9)
        assertEquals(100, c.battery)
        assertEquals("Green", c.team)
        assertTrue(c.isMeshNode && c.hasPosition)
    }

    @Test
    fun parse_controlTrafficAndGarbageAreIgnored() {
        val pong = "<event version=\"2.0\" uid=\"takPong\" type=\"t-x-d-d\" time=\"x\" start=\"x\" stale=\"x\" how=\"m-g\">" +
            "<point lat=\"0\" lon=\"0\" hae=\"0\" ce=\"9999999.0\" le=\"9999999.0\"/><detail/></event>"
        assertEquals(Cot.Event.Other, Cot.parse(pong))
        assertEquals(Cot.Event.Other, Cot.parse("not xml at all"))
        // Out-of-range coordinates are not a position.
        assertEquals(Cot.Event.Other, Cot.parse(contact.replace("lat='39.7672448'", "lat='539.0'")))
    }

    @Test
    fun chat_roundTripsAndEscapesText() {
        val xml = Cot.chat("BASTION-ABCD1234", "BASTION", "Rally <north> & \"wait\"", now = 0L)
        assertTrue(xml.contains("type=\"b-t-f\""))
        assertTrue(xml.contains("Rally &lt;north&gt; &amp; &quot;wait&quot;"))
        val chat = (Cot.parse(xml, now = 9L) as Cot.Event.Chat).chat
        assertEquals("BASTION", chat.sender)
        assertEquals("Rally <north> & \"wait\"", chat.text)
        assertEquals("All Chat Rooms", chat.room)
    }

    @Test
    fun distance_isRoughlyRight() {
        // Sim A (39.7392, -104.9903) to Sim B (39.75, -105.0): about 1.46 km.
        val d = Cot.distanceMeters(39.7392, -104.9903, 39.75, -105.0)
        assertTrue(d > 1300 && d < 1600)
    }

    @Test
    fun atakPackage_movesManifestIntoManifestFolder() {
        val src = java.io.ByteArrayOutputStream()
        java.util.zip.ZipOutputStream(src).use { z ->
            for ((n, c) in listOf("manifest.xml" to "<m/>", "server.pref" to "<p/>", "client.p12" to "KEY")) {
                z.putNextEntry(java.util.zip.ZipEntry(n)); z.write(c.toByteArray()); z.closeEntry()
            }
        }
        val out = java.io.ByteArrayOutputStream()
        AtakPackage.repack(src.toByteArray().inputStream(), out)
        val names = HashMap<String, String>()
        java.util.zip.ZipInputStream(out.toByteArray().inputStream()).use { z ->
            while (true) { val e = z.nextEntry ?: break; names[e.name] = String(z.readBytes()) }
        }
        assertEquals(setOf("MANIFEST/manifest.xml", "server.pref", "client.p12"), names.keys)
        assertEquals("<m/>", names["MANIFEST/manifest.xml"])
        assertEquals("KEY", names["client.p12"])
    }

    // The samples below follow ATAK-CIV's own writers (EmergencyManager, RangeAndBearingMapItem, DrawingCircle,
    // DrawingRectangle, MedLineView), read 2026-12-01.
    private fun ev(
        uid: String, type: String, detail: String,
        point: String = "<point lat='40.0' lon='-105.0' hae='1600' ce='9999999.0' le='9999999.0'/>",
        stale: String = "2026-12-01T20:10:00.000Z",
    ) = "<event version='2.0' uid='$uid' type='$type' time='2026-12-01T20:00:00.000Z' start='2026-12-01T20:00:00.000Z' " +
        "stale='$stale' how='h-e'>$point<detail>$detail</detail></event>"

    @Test
    fun alert_911AndItsCancel() {
        val alert = ev("ANDROID-abc-9-1-1", "b-a-o-tbl",
            "<link uid='ANDROID-abc' type='a-f-G-U-C' relation='p-p'/><contact callsign='RANGER-Alert'/><emergency type='911 Alert'>RANGER</emergency>",
            stale = "2026-12-01T20:00:10.000Z")
        val a = (Cot.parse(alert, now = 7L) as Cot.Event.Alert).alert
        assertEquals(AlertKind.EMERGENCY_911, a.kind)
        assertEquals("RANGER", a.sender)
        assertEquals("ANDROID-abc", a.senderUid)
        assertEquals(40.0, a.lat!!, 1e-9)
        assertEquals(java.time.Instant.parse("2026-12-01T20:00:10Z").toEpochMilli(), a.staleAt)
        val cancel = ev("ANDROID-abc-9-1-1", "b-a-o-can", "<emergency cancel='true'>RANGER</emergency>")
        assertEquals(Cot.Event.AlertCancel("ANDROID-abc-9-1-1", null), Cot.parse(cancel))
        for ((type, kind) in listOf("b-a-o-pan" to AlertKind.RING_THE_BELL, "b-a-o-opn" to AlertKind.IN_CONTACT,
                "b-a-g" to AlertKind.GEOFENCE, "b-a-o-c" to AlertKind.CUSTOM)) {
            assertEquals(kind, (Cot.parse(alert.replace("b-a-o-tbl", type)) as Cot.Event.Alert).alert.kind)
        }
    }

    @Test
    fun delete_namesTheMarker() {
        val del = ev("del-1", "t-x-d-d", "<link uid='marker-7' relation='none' type='none'/><__forcedelete/>")
        assertEquals(Cot.Event.Delete("marker-7"), Cot.parse(del))
    }

    @Test
    fun marker_staleAffiliationRemarksAccuracy() {
        val xml = ev("m-1", "a-h-G", "<contact callsign='Vehicle &amp; 2'/><remarks>Seen moving north</remarks>",
            point = "<point lat='40.1' lon='-105.2' hae='0' ce='12.5' le='9999999.0'/>")
        val c = (Cot.parse(xml) as Cot.Event.Contact).contact
        assertEquals("Vehicle & 2", c.callsign)
        assertEquals(Affiliation.HOSTILE, c.affiliation)
        assertEquals("Seen moving north", c.remarks)
        assertEquals(12.5, c.accuracyM!!, 1e-9)
        val stale = java.time.Instant.parse("2026-12-01T20:10:00Z").toEpochMilli()
        assertEquals(stale, c.staleAt)
        assertTrue(c.isStale(stale + 1) && !c.isStale(stale - 1))
        assertEquals(Affiliation.FRIEND, Affiliation.of("a-f-G-U-C"))
        assertEquals(Affiliation.SUSPECT, Affiliation.of("a-s-G"))
        assertEquals(Affiliation.NEUTRAL, Affiliation.of("a-n-G"))
        assertEquals(Affiliation.UNKNOWN, Affiliation.of("a-u-G"))
        assertEquals(Affiliation.POINT, Affiliation.of("b-m-p-s-p-i"))
        // A drawn point and a map point are markers too.
        assertTrue(Cot.parse(ev("p-1", "u-d-p", "<contact callsign='Cache'/>")) is Cot.Event.Contact)
        assertTrue(Cot.parse(ev("p-2", "b-m-p-w", "<contact callsign='CP1'/>")) is Cot.Event.Contact)
    }

    @Test
    fun route_readsItsCheckpointsInOrder() {
        val xml = ev("route-1", "b-m-r",
            "<link uid='cp1' callsign='CP1' type='b-m-p-w' point='40.0,-105.0,1600' relation='c'/>" +
                "<link uid='cp2' callsign='CP2' type='b-m-p-c' point='40.01,-105.01' relation='c'/>" +
                "<link uid='cp3' callsign='CP3' type='b-m-p-w' point='40.02,-105.0,1650.0' relation='c'/>" +
                "<link_attr color='-16776961' method='Walking' direction='Infil' routetype='Primary'/><contact callsign='Route North'/>")
        val d = (Cot.parse(xml) as Cot.Event.Drawing).drawing
        assertEquals(DrawingKind.ROUTE, d.kind)
        assertEquals("Route North", d.name)
        assertEquals(listOf(40.0 to -105.0, 40.01 to -105.01, 40.02 to -105.0), d.points)
        assertEquals(-16776961, d.color)
    }

    @Test
    fun shapes_lineAreaRectangleCircleRangeLine() {
        val line = ev("s-1", "u-d-f", "<link point='40.0, -105.0'/><link point='40.1, -105.1'/><strokeColor value='-65536'/><contact callsign='Fence'/>")
        val l = (Cot.parse(line) as Cot.Event.Drawing).drawing
        assertEquals(DrawingKind.LINE, l.kind)
        assertEquals(-65536, l.color)
        val area = ev("s-2", "u-d-f", "<link point='40.0,-105.0'/><link point='40.1,-105.0'/><link point='40.1,-105.1'/><link point='40.0,-105.0'/>")
        assertEquals(DrawingKind.AREA, (Cot.parse(area) as Cot.Event.Drawing).drawing.kind)
        val other = ev("s-3", "u-d-f", "<shape><polyline closed='true'><vertex lat='40.0' lon='-105.0'/><vertex lat='40.1' lon='-105.0'/>" +
            "<vertex lat='40.1' lon='-105.1'/></polyline></shape>")
        assertEquals(DrawingKind.AREA, (Cot.parse(other) as Cot.Event.Drawing).drawing.kind)
        val rect = ev("s-4", "u-d-r", "<link point='40.0,-105.0'/><link point='40.0,-104.9'/><link point='39.9,-104.9'/><link point='39.9,-105.0'/>")
        assertEquals(4, (Cot.parse(rect) as Cot.Event.Drawing).drawing.points.size)
        val circle = ev("s-5", "u-d-c-c", "<shape><ellipse major='250.0' minor='250.0' angle='360'/></shape>" +
            "<link uid='s-5.Style' type='b-x-KmlStyle' relation='p-c'/>")
        val c = (Cot.parse(circle) as Cot.Event.Drawing).drawing
        assertEquals(DrawingKind.CIRCLE, c.kind)
        assertEquals(250.0, c.radiusM!!, 1e-9)
        // An ellipse stores its axes differently: left to ATAK, never drawn as a wrong circle.
        assertEquals(Cot.Event.Other, Cot.parse(circle.replace("u-d-c-c", "u-d-c-e")))
        // Range line: 1000 m due east (true) of the start.
        val rb = ev("s-6", "u-rb-a", "<range value='1000.0'/><bearing value='90.0'/><inclination value='0.0'/>" +
            "<rangeUnits value='1'/><bearingUnits value='0'/><northRef value='1'/>")
        val r = (Cot.parse(rb) as Cot.Event.Drawing).drawing
        assertEquals(DrawingKind.RANGE_BEARING, r.kind)
        assertEquals(1000.0, Cot.distanceMeters(r.points[0].first, r.points[0].second, r.points[1].first, r.points[1].second), 1.0)
        assertTrue(r.points[1].second > -105.0 && kotlin.math.abs(r.points[1].first - 40.0) < 0.001)
        // Fewer than two points is not a shape.
        assertEquals(Cot.Event.Other, Cot.parse(ev("s-7", "u-d-f", "<link point='40.0,-105.0'/>")))
    }

    @Test
    fun casevac_showsTheNineLinesInPlainWords() {
        val xml = ev("casevac-1", "b-r-f-h-c",
            "<_medevac_ title='CASEVAC.1' freq='38.90' urgent='2' priority='0' routine='1' hoist='true' ventilator='false' " +
                "litter='2' ambulatory='1' security='2' hlz_marking='2' us_military='3' terrain_slope='false' terrain_slope_dir='N'/>" +
                "<contact callsign='CASEVAC.1'/><remarks>Two with leg injuries</remarks>")
        val c = (Cot.parse(xml) as Cot.Event.Casevac).casevac
        assertEquals("CASEVAC.1", c.title)
        assertEquals(40.0, c.lat!!, 1e-9)
        val f = c.fields.toMap()
        assertEquals("38.90", f["Line 2 radio frequency"])
        assertEquals("2", f["Line 3 urgent patients"])
        assertEquals("1", f["Line 3 routine patients"])
        assertEquals("yes", f["Line 4 hoist"])
        assertEquals("E - Enemy troops, approach with caution", f["Line 6 security at pickup site"])
        assertEquals("C - Smoke", f["Line 7 pickup site marking"])
        assertEquals("Two with leg injuries", f["remarks"])
        // Zero patients, unticked boxes and a slope direction without a slope are left out.
        assertTrue(f.keys.none { "priority" in it || "ventilator" in it || "slope" in it })
        assertEquals("Line 2 radio frequency", c.fields.first().first)
        // "No enemy" is position 0 and must not be dropped as an empty value.
        val calm = (Cot.parse(xml.replace("security='2'", "security='0'")) as Cot.Event.Casevac).casevac.fields.toMap()
        assertEquals("N - No enemy troops in area", calm["Line 6 security at pickup site"])
    }

    /**
     * A CASEVAC that crossed the mesh is rebuilt by Meshtastic's TAKPacket-SDK (`CotXmlBuilder`), which writes letters
     * and names, not ATAK's list positions, plus the HLZ brief and ZMIST lines. Attribute set from the SDK's own fixture
     * `casevac_medline.xml` and builder (read 12-02).
     */
    @Test
    fun casevac_readsMeshtasticSpellings() {
        val xml = ev("casevac-2", "b-r-f-h-c",
            "<contact callsign='M-1'/><_medevac_ title='M-1' medline_remarks='2 litter 1 amb' freq='38.90' precedence='Urgent' " +
                "urgent='2' priority='1' hoist='true' extraction_equipment='true' litter='2' ambulatory='1' security='P' " +
                "hlz_marking='Smoke' zone_prot_marker='Green smoke' us_military='2' non_us_military='1' terrain_slope='true' " +
                "terrain_slope_dir='NE' terrain_loose='true' marked_by='VS-17 panel' winds_are_from='270'>" +
                "<zMistsMap><zMist title='P1' z='Z1' m='GSW' i='left leg' s='alert' t='TQ'/><zMist title='P2'/></zMistsMap></_medevac_>")
        val f = (Cot.parse(xml) as Cot.Event.Casevac).casevac.fields.toMap()
        assertEquals("Urgent", f["Line 3 precedence"])
        assertEquals("yes", f["Line 4 extraction equipment"])
        assertEquals("P - Possible enemy troops in area", f["Line 6 security at pickup site"])
        assertEquals("C - Smoke", f["Line 7 pickup site marking"])
        assertEquals("1", f["Line 8 non-US military"])
        assertEquals("NE", f["Line 9 slope direction"])
        assertEquals("VS-17 panel", f["HLZ brief: marked by"])
        assertEquals("270", f["HLZ brief: winds from"])
        assertEquals("2 litter 1 amb", f["Remarks"])
        assertEquals("zap number Z1; mechanism GSW; injuries left leg; signs alert; treatment TQ", f["ZMIST P1"])
        assertTrue("an empty ZMIST line is left out", "ZMIST P2" !in f)
        // Every security letter and marking name; unknown text is shown as sent, never guessed.
        fun sec(v: String) = (Cot.parse(xml.replace("security='P'", "security='$v'")) as Cot.Event.Casevac).casevac.fields.toMap()["Line 6 security at pickup site"]
        assertEquals("N - No enemy troops in area", sec("N"))
        assertEquals("E - Enemy troops, approach with caution", sec("E"))
        assertEquals("X - Enemy troops, armed escort required", sec("X"))
        assertEquals("Hostile ridge", sec("Hostile ridge"))
        fun hlz(v: String) = (Cot.parse(xml.replace("hlz_marking='Smoke'", "hlz_marking='$v'")) as Cot.Event.Casevac).casevac.fields.toMap()["Line 7 pickup site marking"]
        assertEquals("A - Panels", hlz("Panels"))
        assertEquals("B - Pyrotechnic signal", hlz("Pyro"))
        assertEquals("D - None", hlz("None"))
        assertEquals("E - Other", hlz("Other"))
    }

    /**
     * Measured 12-02 (ATAK 5.5.1.8 → Meshtastic Android 2.8.4 → radios on 2.8.3): ATAK's CASEVAC crosses the mesh as a
     * plain marker (the SDK picks "marker" before "CASEVAC" because ATAK adds a colour), so it arrives with no 9-line.
     */
    /**
     * The 9-line as Meshtastic rebuilds an ATAK 5.5.1.8 CASEVAC once its SDK keeps it (TAKPacket-SDK fix, measured
     * end to end 12-02): ATAK's list positions for Lines 6/7, `nonus_*`, and freq "0.0" for "none entered".
     */
    @Test
    fun casevac_atakFormatEndToEnd() {
        val f = (Cot.parse(ev("casevac-4", "b-r-f-h-c",
            "<contact callsign='SDK FIX TEST'/><_medevac_ title='SDK FIX TEST' freq='0.0' urgent='1' priority='2' " +
                "hoist='true' litter='1' ambulatory='1' security='1' hlz_marking='2' us_military='1' us_civilian='1' " +
                "nonus_military='1' nonus_civilian='1' terrain_slope='true' terrain_slope_dir='N' terrain_loose='true'/>"))
            as Cot.Event.Casevac).casevac.fields.toMap()
        assertTrue("no frequency entered is not shown", f.keys.none { "frequency" in it })
        assertEquals("P - Possible enemy troops in area", f["Line 6 security at pickup site"])
        assertEquals("C - Smoke", f["Line 7 pickup site marking"])
        assertEquals("1", f["Line 8 non-US military"])
        assertEquals("1", f["Line 8 non-US civilian"])
        assertEquals("N", f["Line 9 slope direction"])
        assertEquals("38.90", (Cot.parse(ev("casevac-5", "b-r-f-h-c", "<_medevac_ freq='38.90'/>")) as Cot.Event.Casevac)
            .casevac.fields.toMap()["Line 2 radio frequency"])
    }

    @Test
    fun casevac_markerOnlyArrivalHasNoFields() {
        val c = (Cot.parse(ev("casevac-3", "b-r-f-h-c", "<contact callsign='MONARCH.1'/><color argb='-1'/>")) as Cot.Event.Casevac).casevac
        assertEquals("MONARCH.1", c.title)
        assertTrue(c.fields.isEmpty())
    }

    @Test
    fun time_parsesCotTimesAndRejectsJunk() {
        assertEquals(0L, Cot.time("1970-01-01T00:00:00.000Z"))
        assertEquals(null, Cot.time("x"))
        assertEquals(null, Cot.time(null))
    }
}
