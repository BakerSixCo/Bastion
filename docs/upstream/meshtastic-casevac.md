# Draft report for Meshtastic: ATAK CASEVAC loses its 9-line over the mesh

**Status: posted 2026-12-02 with the owner's OK:** https://github.com/meshtastic/TAKPacket-SDK/issues/261 .
**Fix:** branch fix/casevac-atak-9-line on the BakerSixCo fork (https://github.com/BakerSixCo/TAKPacket-SDK/tree/fix/casevac-atak-9-line; CI green on all five bindings; upstream PR awaiting the owner's OK) (owner: "fix it so it works"). A live capture of ATAK 5.5.1.8 confirmed the second issue below
(`security="1"` for "P"), and showed a third: ATAK reads Lines 6/7 with `Integer.parseInt`, so the SDK's letters
made a receiving ATAK show "N - No enemy". Target:
`meshtastic/TAKPacket-SDK` (the parser lives there; Meshtastic Android uses it through `TakSdkCompressor`).

---

**Title:** CASEVAC (b-r-f-h-c) from ATAK is sent as a Marker, dropping the whole 9-line

**Versions:** ATAK-CIV 5.5.1.8 (Play Store), Meshtastic Android 2.8.4, firmware 2.8.3 (meshtasticd `--sim`, two
nodes), TAKPacket-SDK master at fc214cf4 (read 2026-12-02).

**What happens.** In ATAK, Tools → CASEVAC, fill in the 9-line (Line 6 "P - Possible enemy", Line 7 "C - Smoke"),
Send → Broadcast. The ATAK_PLUGIN_V2 packet heard on the other node decodes to:

```
cot_type_id: CotType_b_r_f_h_c
how: CotHow_h_g_i_g_o
callsign: "MONARCH.1"
...
marker {
  color: White
  color_argb: 4294967295
}
```

No `casevac` payload: precedence, patients, security, marking, remarks, ZMIST are all gone. The receiving ATAK (and any
other TAK client) gets a CASEVAC icon with no 9-line. Reproduced twice.

**Why.** `CotXmlParser.parse` sets `hasMarkerData = true` for any `<color argb=…>` element (the `"color"` branch), and
ATAK's CASEVAC event carries one. The final payload `when` tests `hasMarkerData` before `hasCasevacData`, so the
Marker branch wins even though `_medevac_` was parsed (`hasCasevacData` is also forced true for type `b-r-f-h-c`).

**Suggested fix.** Test `hasCasevacData` (or `cotTypeStr == "b-r-f-h-c"`) before `hasMarkerData` in that `when`,
and add a golden test with ATAK's real CASEVAC detail (it includes `<color argb="-1"/>`).

**Second issue, found by reading (not yet reproduced live; it only shows once the first is fixed).** ATAK's
`MedLineView` stores Lines 6 and 7 as the spinner position:

```java
marker.setMetaString("security", "" + m_BtnLineSix.getSelectedItemPosition());
marker.setMetaString("hlz_marking", "" + m_BtnLineSeven.getSelectedItemPosition());
```

(ATAK-CIV `atak/ATAK/app/src/main/java/com/atakmap/android/medline/MedLineView.java`, lines 1494–1499; Line 6's list
starts with "N - No enemy troops in area", Line 7's with "A - Panels"). `parseCasevacEnum` maps a numeric value
straight to the enum, where 1 = `Security_NoEnemy` and 1 = `HlzMarking_Panels`. So ATAK's "0" (no enemy) becomes
Unspecified and is dropped, and ATAK's "1" (possible enemy) becomes "N", i.e. no enemy. For a CASEVAC pickup site,
that error points toward the safer reading. Suggested fix: when the value is numeric and came from ATAK's MedLine
(no name match), map position *n* to enum *n + 1*. Please check this against current ATAK 5.x output. We could not
capture ATAK 5.5's raw CoT on our emulator (its UDP output fails there, and its database is encrypted).

**How we tested.** A small script sends and decodes TAKPacketV2 on port 78 (flags byte plus a zstd frame without its
magic, using `dict_non_aircraft.zstd` from the APK). Alerts, markers, routes, polygons and circles from another node
all arrived correctly in ATAK and in our app. CASEVAC was the only payload that lost data.
