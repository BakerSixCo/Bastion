# BASTION phone check (PC side, read-only). Run after tools\provision.ps1 on every physical phone.
# Every problem found on a real phone becomes a check here (owner 2026-11-30), so the next phone is tested for it.
#
#   powershell -File tools\phone-check.ps1                    # the only connected device
#   powershell -File tools\phone-check.ps1 -Serial <S24-serial>
#
# Prints PASS / FAIL / INFO per item, then the checks that still need a person. Exit code 1 if any FAIL.
# It changes nothing on the phone.
param(
    [string]$Serial = '',
    [string]$Kit = (Join-Path $PSScriptRoot 'kit'),
    [string]$Maps = (Join-Path $PSScriptRoot 'maps'),
    # The phone was provisioned with provision.ps1 -WithChatModel (debug/eval phones only). Release builds have no
    # chat model (owner 2026-12-07), so without it the model is not checked.
    [switch]$WithChatModel
)
$ErrorActionPreference = 'Stop'
$adb = Join-Path $env:LOCALAPPDATA 'Android\Sdk\platform-tools\adb.exe'
$pkg = 'com.bastion.terminal'
# 'Continue' inside: in Windows PowerShell 5.1 a native command's stderr under 'Stop' is a terminating error, even with
# 2>$null (found 12-02: a release build's "run-as: package not debuggable" ended the whole check).
function A { $ErrorActionPreference = 'Continue'; $out = if ($Serial) { & $adb -s $Serial @args 2>$null } else { & $adb @args 2>$null }; ($out | Out-String).Trim() }
$script:fails = 0
function Check([string]$name, [bool]$ok, [string]$detail, [string]$found = '') {
    $tag = if ($ok) { 'PASS' } else { $script:fails++; 'FAIL' }
    $line = "[$tag] $name - $detail"
    if ($found) { $line += "  (found $found)" }
    Write-Host $line
}
function Info([string]$name, [string]$detail) { Write-Host "[INFO] $name - $detail" }

$abi = A shell getprop ro.product.cpu.abi
# A release build in kiosk mode on a device-owner phone turns USB debugging off (KioskPolicy, harden-1): seen on the
# S24+ 12-11, adb lost the phone the moment BASTION started after an update. Builds before the 12-11 kiosk fix could leave
# Settings blocked and debugging restricted after kiosk was turned off from Home; a restart clears both (emulator 12-11).
if (-not $abi) { throw 'No device found. Connect the phone with USB debugging on. If BASTION is in kiosk mode (release build): turn "Lock phone to BASTION" off in BASTION > Settings > Device manager, restart the phone, then turn USB debugging back on in Settings > Developer options.' }
$model = A shell getprop ro.product.model
$sdk = [int](A shell getprop ro.build.version.sdk)
Info 'Phone' "$model, Android $(A shell getprop ro.build.version.release) (SDK $sdk), $abi"
Check 'ABI' ($abi -eq 'arm64-v8a') 'arm64-v8a'
Check 'Android version' ($sdk -ge 29) 'Android 10 or later'

# BASTION is the newest build of its type made on this PC (11-30: the phone ran an older build than the one tested).
$pkgInfo = A shell dumpsys package $pkg
$type = if ($pkgInfo -match 'pkgFlags=\[[^\]]*DEBUGGABLE') { 'debug' } else { 'release' }
$apkPath = ((A shell pm path $pkg) -replace 'package:', '').Trim()
$phoneHash = if ($apkPath) { ((A shell sha256sum "'$apkPath'") -split '\s+')[0] } else { '' }
$local = Get-ChildItem (Join-Path $PSScriptRoot "..\android\app\build\outputs\apk\$type") -Filter "*$abi*.apk" -ErrorAction SilentlyContinue |
    Sort-Object LastWriteTime -Descending | Select-Object -First 1
if (-not $phoneHash) { Check 'BASTION installed' $false 'com.bastion.terminal is installed' }
elseif (-not $local) { Info 'BASTION build' "$type build installed; no local $type APK to compare (build it first)" }
else {
    $localHash = (Get-FileHash $local.FullName -Algorithm SHA256).Hash.ToLower()
    Check 'BASTION build is current' ($phoneHash -eq $localHash) "$type APK built $($local.LastWriteTime.ToString('MM-dd HH:mm')) ($($localHash.Substring(0, 12)))" $phoneHash.Substring(0, 12)
}

# Device manager and home screen.
$owners = A shell dpm list-owners
Check 'Device manager' ($owners -match [regex]::Escape("$pkg/")) 'BASTION is device owner'
$homeApp = A shell cmd package resolve-activity -c android.intent.category.HOME -a android.intent.action.MAIN
Check 'Home screen' ($homeApp -match "$pkg\.HomeAlias") 'BASTION is the home screen ("Apply setup")'

# Kit apps (found 11-30: Install kit apps must be tapped; Organic Maps was dropped 11-25).
$packages = A shell pm list packages
Check 'Meshtastic installed' ($packages -match 'package:com\.geeksville\.mesh\b') 'com.geeksville.mesh'
Check 'ATAK-CIV installed' ($packages -match 'package:com\.atakmap\.app\.civ\b') 'com.atakmap.app.civ'
Check 'Kiwix installed' ($packages -match 'package:org\.kiwix\.kiwixmobile') 'org.kiwix.kiwixmobile(.standalone)'
Check 'F-Droid installed' ($packages -match 'package:org\.fdroid\.fdroid\b') 'org.fdroid.fdroid (app store, owner 11-30)'
Check 'Organic Maps absent' (-not ($packages -match 'organicmaps')) 'not a companion app since 11-25'
# A BASTION phone is still a phone (S24+ 11-30: "Hide other apps" had hidden the dialer and messaging apps).
$dial = A shell cmd package resolve-activity --brief -a android.intent.action.DIAL
$text = A shell cmd package resolve-activity --brief -a android.intent.action.SENDTO -d smsto:0
$sos = A shell cmd package resolve-activity --brief -a android.intent.action.CALL_EMERGENCY -d tel:911
Check 'Phone app' ($dial -notmatch 'No activity found') 'something handles normal calls (dialer not hidden)' (($dial -split "`n")[-1])
Check 'Messages app' ($text -notmatch 'No activity found') 'something handles texts (messaging not hidden)' (($text -split "`n")[-1])
Check 'Emergency calls' ($sos -notmatch 'No activity found') 'the emergency call screen is reachable' (($sos -split "`n")[-1])
# Home's Messages tile opens the app holding the SMS role. Without one it falls back to Android's chooser, which kiosk
# mode blocks (S24+ 12-05: Google and Samsung Messages both installed, and the tile did nothing).
$smsRole = ((A shell cmd role get-role-holders android.app.role.SMS) -join '').Trim()
Check 'Default texting app' ($smsRole -match '^[\w.]+$') 'an app holds the SMS role (Home''s Messages tile opens it)' $smsRole
# Kiosk mode must allow Android's install screen, or F-Droid cannot install anything (S24+ 12-01: kiosk was locked).
$kiosk = A shell dumpsys activity activities
if ($kiosk -match 'mLockTaskModeState=LOCKED') {
    $installer = ((A shell pm list packages) -split "`r?`n" | ForEach-Object { $_.Trim() } | Where-Object { $_ -match '^package:com\.(google\.)?android\.packageinstaller$' } | Select-Object -First 1)
    $installer = if ($installer) { "$installer" -replace '^package:', '' } else { '' }
    $lockTask = ((A shell dumpsys device_policy) -split "`n" | Where-Object { $_ -match 'LockTaskPolicy \{mPackages=' } | Select-Object -Last 1)
    Check 'Install screen allowed in kiosk' ($installer -and $lockTask -match ([regex]::Escape($installer) + '[,;]')) 'lock-task packages include the package installer' $installer
} else { Info 'Kiosk' 'not locked (install screen check skipped)' }

# Permissions and access.
$listeners = A shell settings get secure enabled_notification_listeners
Check 'Mesh inbox access' ($listeners -match [regex]::Escape("$pkg/")) 'notification access for MeshInboxService'
$perms = A shell dumpsys package $pkg
Check 'Location permission' ($perms -match 'ACCESS_FINE_LOCATION: granted=true') 'BASTION has fine location'

# Location (found 11-30: set up offline, Android's Location was off and BASTION said nothing).
$locMode = A shell settings get secure location_mode
Check 'Location on' ($locMode -ne '0') 'Android Location setting is on' "location_mode=$locMode"

# Model (12-02: importing by file picker was a chore; provision.ps1 now copies the model that suits the phone to
# BASTION's models folder, and BASTION imports it on start and deletes that copy). The chosen model still there means
# BASTION has not been opened since, or the import failed (Home > Local AI says why). Same rule as provision.ps1.
$waiting = @(A shell "ls /sdcard/Android/media/$pkg/models/ 2>/dev/null" | ForEach-Object { "$_".Trim() } | Where-Object { $_ -match '\.litertlm$' })
$kitModels = @(Get-ChildItem $Kit -File -Filter '*.litertlm' -ErrorAction SilentlyContinue | Sort-Object Length)
$chosen = $null
# Only with -WithChatModel: release builds have no chat model (owner 2026-12-07), so a missing one is never a FAIL.
if (-not $WithChatModel) { Info 'Chat model' 'not checked: release builds have none (use -WithChatModel on a debug/eval phone)' }
if ($kitModels -and $WithChatModel) {
    $memKb = [long](("$(A shell grep MemTotal /proc/meminfo)") -replace '\D', '')
    $share = 0.35
    $fit = @($kitModels | Where-Object { $_.Length -le $memKb * 1024 * $share })
    $chosen = if ($fit) { $fit[-1].Name } else { $kitModels[0].Name }
    Check 'AI model imported' ($waiting -notcontains $chosen) "$chosen (chosen for this phone's memory) is not waiting in the models folder; open BASTION once after provision.ps1" ($waiting -join ', ')
}
$others = @($waiting | Where-Object { $_ -ne $chosen })
if ($others) { Info 'Models folder' "also holds $($others -join ', '): not used on this phone; delete to free space" }
$imported = A shell run-as $pkg ls files/models
if ($LASTEXITCODE -eq 0 -and $imported) { Info 'Imported models' ($imported -replace "`r?`n", ', ') }
else { Info 'Imported models' 'none readable (none imported, or a release build)' }

# Reference files, documents, maps (found 11-30: doc subfolders and map packs were not copied).
$media = "/sdcard/Android/media/$pkg"
$zimKit = @(Get-ChildItem $Kit -File -Filter '*.zim' -ErrorAction SilentlyContinue).Count
$zimPhone = [int](A shell "ls $media/zim/*.zim 2>/dev/null | wc -l")
Check 'Reference ZIMs' ($zimPhone -ge $zimKit) "$zimKit from the kit" "$zimPhone"
$docKit = @(Get-ChildItem (Join-Path $Kit 'docs') -File -Recurse -ErrorAction SilentlyContinue).Count
$docPhone = [int](A shell "find $media/docs -type f 2>/dev/null | wc -l")
Check 'Documents (with subfolders)' ($docPhone -ge $docKit) "$docKit from the kit" "$docPhone"
$refKit = @(Get-ChildItem (Join-Path $Kit 'docs\reference') -File -ErrorAction SilentlyContinue).Count
if ($refKit -gt 0) {
    $refPhone = [int](A shell "ls $media/docs/reference 2>/dev/null | wc -l")
    Check 'Reference documents' ($refPhone -ge $refKit) "$refKit in docs\reference" "$refPhone"
}
$packs = @(Get-ChildItem $Maps -File -Filter '*.bmap' -ErrorAction SilentlyContinue | Where-Object { $_.BaseName -notmatch '^roadtest|roadsonly$' })
$mapKit = @($packs | Where-Object { -not ($packs.BaseName -contains "$($_.BaseName)-roads") }).Count
$mapPhone = [int](A shell "ls $media/maps/*.bmap 2>/dev/null | wc -l")
Check 'Map packs' ($mapPhone -ge 1 -and $mapPhone -ge $mapKit) "$mapKit from tools\maps" "$mapPhone"

# Privacy (found 11-30: BastionZim / BastionAI logged the user's question words and article titles). Debug builds
# may log for evals; a release build must not put question text in the system log.
$debuggable = $perms -match 'flags=\[[^\]]*DEBUGGABLE'
$leaks = A shell 'logcat -d -s BastionZim:I BastionAI:I BastionMesh:I'
$leaky = $leaks -match 'query=\[|titleLookup|zimArticles=|sender='
if ($debuggable) { Info 'Question text in log' ("debug build: " + $(if ($leaky) { 'present (allowed in debug only)' } else { 'none seen' })) }
else { Check 'Question text in log' (-not $leaky) 'release build logs no question words or titles' }

# Who can change BASTION's device controls (12-01: the S24+ had no screen lock and no app PIN, so Settings shows them
# to anyone holding the phone). The owner's choice, so INFO, not FAIL.
$cred = ((A shell 'dumpsys lock_settings') -split "`r?`n" | Where-Object { $_ -match 'CredentialType:' } | Select-Object -First 1) -replace '.*CredentialType:\s*', ''
Info 'Screen lock' $(if ($cred -eq 'NONE') { 'none: anyone holding the phone can open it and BASTION''s device controls (set an app PIN or a screen lock)' } else { $cred.Trim() })

# Kiosk (lock task). While LOCKED, Android will not let a test activity finish, so Compose UI tests hang at teardown
# ("Activity never becomes requested state DESTROYED"; S24+ 12-01). Run UI tests on the emulator, not on a kiosk phone.
$lockTask = ((A shell 'dumpsys activity activities') -split "`r?`n" | Where-Object { $_ -match 'mLockTaskModeState=' } | Select-Object -First 1) -replace '.*mLockTaskModeState=', ''
Info 'Kiosk (lock task)' $(if ($lockTask.Trim() -eq 'LOCKED') { 'LOCKED: instrumented UI tests cannot run on this phone (run them on the emulator)' } else { $lockTask.Trim() })

# Push-to-talk needs the Vosk speech model from the kit (12-01: the S24+ had no offline speech pack of its own).
$speechModel = (A shell 'ls /sdcard/Android/media/com.bastion.terminal/speech/*/am/final.mdl 2>/dev/null') -match 'final\.mdl'
Check 'Speech model' $speechModel 'push-to-talk model in BASTION''s speech folder (provision.ps1 copies kit\speech)'

# Guides meaning search needs the measured EmbeddingGemma 2 file (guide-challenge-1); the app checks its SHA-256 itself.
$meaningSize = (A shell 'stat -c %s /sdcard/Android/media/com.bastion.terminal/embedding/embeddinggemma-2-740m.litertlm 2>/dev/null')
Check 'Meaning model' ("$meaningSize".Trim() -eq '484622336') 'EmbeddingGemma 2 in BASTION''s embedding folder (provision.ps1 copies it)'

$df = (A shell df -h /data) -split "`n" | Select-Object -Last 1
Info 'Storage' ($df -replace '\s+', ' ')

Write-Host ''
Write-Host 'Still needs a person (record results in docs/status.md, labelled "tested on <phone>"):'
Write-Host '  - GPS: first fix outdoors with no internet (S24+ 11-30: 62 s).'
Write-Host '  - Mesh: Meshtastic linked to a simulated or real radio; a typed reply from the BASTION inbox arrives with the exact text.'
Write-Host '  - Map: open Map, then "python -I tools/map-journey.py --serial <phone> --label <build>" (SurfaceFlinger frames; target 0 frozen, p99 under 33 ms).'
Write-Host '  - Channel QR (FAQ, from Meshtastic docs, not yet seen): Meshtastic > Settings > Channels shows the QR; a second phone scans it and adds the channel. Fix the FAQ if the screens differ. (Contact QR from the owner 12-01: share = Nodes > your radio > Actions > Share contact; import = scan it with the phone''s camera app, the link opens in Meshtastic, add the contact.)'
Write-Host '  - Team alert vibration: Mesh > Units and TAK > "Feel the team alert vibration": felt in a front pocket, not heard at arm''s length in a quiet room; also with the phone on Mute (alarm vibrations ignore Mute).'
Write-Host '  - ATAK: Mesh > Units and TAK > "Send to ATAK"; ATAK imports it and its TAK server dot turns green (emulator 12-01: Import > Choose App greys out .zip files).'
Write-Host '  - Radio firmware: every radio on 2.8.1 or newer (Meshtastic > Connection shows it). Older radios carry TAK positions and chat only: alerts, markers, shapes and CASEVAC are dropped (measured 12-01).'
# Guides replaced the Ask tab on 12-07; library search opens from Guides ("Search the library") or Home's search box.
Write-Host '  - Voice: in Guides, tap the microphone ("Speak a topic"), allow it once, say "burn"; the word fills the topic filter and nothing opens by itself. In library search the words are shown for 2 s, then it searches.'
if ($WithChatModel) { Write-Host '  - Library search (debug/eval phone): Settings > Local AI names the model chosen for this phone (E4B on 12 GB, E2B on 8 GB); search "How do I treat hypothermia?"; note load time, GPU or CPU, and what is shown.' }
else { Write-Host '  - Library search (Guides > "Search the library"): Settings says "This build has no chat model"; search "How do I treat hypothermia?"; if "Check verified answers" is shown, tap it and note what is shown (a short list to pick from, or the sources).' }
Write-Host '  - Routing: a walking route and a driving route across two state packs.'
Write-Host '  - Kiosk: with "Lock phone to BASTION" on, open ATAK: the Home, Recent and Back buttons are there and Home returns to BASTION (S24+ 12-02: no Home button, stuck in ATAK). "Install kit apps" shows "Installing kit apps..." at once.'
Write-Host '  - Library on first start: while documents are being added, Library and Settings show progress, never "No documents yet" or "0 document(s)" (S24+ 12-02, release build: both shown while 214 were already indexed; the indexer held the database).'
Write-Host '  - Colours: Settings, Screen, Light: the bottom bar is light with a dark back button; Dark: the reverse (S24+ 12-01 drew a dark band).'
if ($script:fails) { Write-Host "`n$($script:fails) check(s) failed."; exit 1 } else { Write-Host "`nAll automatic checks passed." }
