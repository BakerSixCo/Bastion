# `disclaimer-1`: must-accept disclaimer on first install and after every app update (owner 11-30)

Lane A. The owner wrote this task and the legal text. **The text in the two sections marked VERBATIM is the owner's, word
for word: never edit, shorten, reflow into different words, or add to it.** Claude's implementation notes follow at the
end; they add no user-visible text.

---

**Owner decision 11-30 (supersedes the versionCode rule below):** "Only when the term change". Ask again **only when the
terms version changes**, not after every app update (standard practice: re-consent on a change of terms; asking at every
update trains people to tap through). So: show the screen when (a) no acceptance is stored, or (b) the stored
**terms version** is lower than the current one (`disclaimer_version`, an integer resource, now 1). An app update with
the same terms shows nothing. Still record versionCode and versionName with each acceptance. Term 13 below is the
owner-approved wording for this (Claude's draft, chosen by the owner 11-30). Tests: shown on first install; shown again
after a terms-version increase; **not** shown after a versionCode increase with the same terms; not shown again for the
same terms. On the emulator: screenshots after a fresh install and after a local terms-version bump (uncommitted).

**Standard: clickwrap consent.** Terms shown clearly, an unticked box the user must tick, an explicit "I agree" button,
and a record of the acceptance. Use the text below exactly as written; never edit or invent legal text. Put it in
`res/values/strings` (`disclaimer_*`), not in code.

## BEHAVIOUR

- Show a full-screen "Before you use BASTION" screen before anything else when (a) no acceptance is stored, or (b) the
  installed versionCode is higher than the one accepted. It cannot be skipped with Back or dismissed.
- Layout: the short notice at the top, then the full terms (scrollable), then an unticked checkbox "I have read and agree
  to these terms", then an "I agree" button. The button is enabled only after the box is ticked AND the full terms have
  been scrolled to the end.
- Store locally only: disclaimer text version, the app versionCode and versionName, the accepted-at time. No network.
- The wipe PIN erases the acceptance (do NOT add it to `KEEP_PREFS`), so a wiped phone asks again.
- Settings → Legal shows the full terms and the stored acceptance date at any time.
- Life-safety exception: a red "Emergency guides" button on the same screen opens the approved emergency guides without
  accepting. Each guide then shows the short notice at the top. The rest of the app stays locked until the user accepts.
- 48 dp targets, TalkBack labels, works in landscape.
- Tests (Compose UI + unit): shown on first install; shown again after a versionCode increase; not shown again for the
  same version; Back cannot dismiss it; the button stays disabled until the box is ticked and the terms are scrolled to
  the end; Emergency guides works without accepting; the wipe clears the acceptance.

## SHORT NOTICE (top of screen) — VERBATIM

BASTION is a reference tool, not a doctor, rescuer or guide. It does not give medical, legal or other professional advice, and it does not diagnose or treat anyone. Its information can be wrong, incomplete or out of date. Maps and routes do not know about rivers, cliffs, closures, weather, private land or other hazards. Radio messages may not arrive. Call emergency services whenever you can reach them, and get trained help as soon as you can. You use BASTION at your own risk.

## FULL TERMS (version 1) — VERBATIM (term 13 as changed by the owner 11-30)

1. Not professional advice. BASTION provides general reference information for education and emergency preparedness. It is not medical, legal, survival or other professional advice, and it is not a substitute for professional care, training or judgment. Nothing in BASTION creates a doctor-patient or any other professional relationship.
2. No guarantee of accuracy. Information in BASTION comes from third-party sources and may be wrong, incomplete, outdated or not right for your situation. AI-generated text, where present, can be wrong even when it cites sources. Always check the sources shown and use your own judgment.
3. Emergencies. BASTION does not contact emergency services. In an emergency, call your local emergency number (911 in the US) whenever you can, and seek professional help as soon as possible.
4. Maps and navigation. Maps, positions, distances, routes and times are estimates. They do not account for terrain hazards, water crossings, weather, closures, private property, road conditions or other dangers. Do not rely on BASTION as your only means of navigation.
5. Radio and messaging. Messages sent or received through BASTION or companion apps may be delayed, altered or never delivered. BASTION cannot confirm delivery. You are responsible for following all laws and licence rules for radio use.
6. Wild foods and plants. Never use BASTION to decide whether a particular mushroom, plant or berry is safe to eat. Text cannot identify a specimen.
7. Hazardous activities. Information about firearms, tools, fire, chemicals, medications or other hazards is for safe handling and reference only. Follow all applicable laws and get proper training.
8. No warranty. BASTION IS PROVIDED "AS IS" AND "AS AVAILABLE", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING ANY WARRANTY OF ACCURACY, RELIABILITY, MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE OR NON-INFRINGEMENT.
9. Limitation of liability. TO THE FULLEST EXTENT PERMITTED BY LAW, THE AUTHORS, CONTRIBUTORS AND DISTRIBUTORS OF BASTION ARE NOT LIABLE FOR ANY INJURY, ILLNESS, DEATH, LOSS OR DAMAGE OF ANY KIND ARISING FROM THE USE OF, OR INABILITY TO USE, BASTION OR ITS INFORMATION, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH HARM.
10. Assumption of risk. You use BASTION voluntarily and at your own risk. You are responsible for your decisions and actions, and for the safety of anyone you assist.
11. Where the law limits these terms. Some places do not allow certain warranty exclusions or liability limits. In those places, these terms apply to the fullest extent the law allows.
12. Licence. BASTION is free software under the GNU General Public License version 3. The licence's own warranty disclaimer and limitation of liability (sections 15 and 16) also apply.
13. Changes. These terms may change with updates. When they change, you will be asked to accept the new terms before using BASTION again.

**Done when:** the tests pass, it is shown on the emulator after a fresh install and after a versionCode bump, and the
screenshots are in the report. Report as usual; do not change any other text.

---

## Claude's implementation notes (best practice; no new user-visible text)

1. **Freeze the text.** Copy the two VERBATIM sections into a test fixture (`src/test/resources/disclaimer-v1.txt`) and
   add a JVM test that the `disclaimer_*` strings, after Android resource unescaping, equal the fixture exactly and that
   the fixture's SHA-256 matches a constant. Android resources need `\'` and `\"` escaping (for example "doctor-patient"
   is fine, `"AS IS"` needs `\"`); the text the user sees must still be identical. Any later wording change then fails a
   test until the owner supplies new text and a new version.
2. **Record.** Store `{text_version: 1, text_sha256, version_code, version_name, accepted_at}` in its own
   SharedPreferences file that is **not** in `AppLock.KEEP_PREFS`. The text hash makes the record show exactly what was
   accepted. Local only, no network.
3. **Scrolled to the end** must also count when the terms fit without scrolling (large screen, landscape, small font)
   and when a TalkBack user moves focus to the last term. Compose brings the focused item into view, so check
   `!scrollState.canScrollForward`, not a scroll gesture. Keep the tick and the scrolled-to-end state across rotation
   (`rememberSaveable`).
4. **One gate, at the root.** Check acceptance once, in the activity's root composable, before navigation is built. It
   then covers `MainActivity` and the `HomeAlias` entry alike, and no screen can be reached through a deep link or
   intent. Use `BackHandler` to swallow Back on the gate. Don't use a dialog: it can be dismissed.
5. **The gate is UI only.** Background services keep running while it shows (`BastionService`, `MeshInboxService` and
   auto-answer if the user had turned it on), so an app update never silently stops the radio. Say in the report how
   this was verified.
6. **Emergency guides without accepting.** These are the same approved flows `guide/` already shows. If none are
   approved, show the existing honest empty state. Each guide shows the short-notice string at the top. Leaving a guide
   returns to the gate.
7. **Tests without the real wipe.** CLAUDE.md: never run the wipe in an instrumented test (it erases the device's real
   data). Prove "the wipe clears the acceptance" with a JVM test on the keep-list: the acceptance prefs name is not in
   `KEEP_PREFS`, so the wipe deletes it.
8. **The versionCode check on the emulator** uses a local, uncommitted bump (build, `install -r`, screenshot, then
   revert). Use `installDebug` + `am instrument` (CLAUDE.md), never `connectedDebugAndroidTest` on the set-up emulator.
   Compose UI testing adds `androidx.compose.ui:ui-test-junit4` (androidTest only, versioned by the Compose BOM) and
   `ui-test-manifest` (debug only). No other new dependencies.
9. **Settings → Legal.** Until `nav-home-1` moves today's Home into Settings, put Legal in today's Home screen; it moves
   with the rest. Show the full terms (same strings), the accepted-at time, and the version name accepted.
