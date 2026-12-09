# BASTION setup tool (PC side). Makes BASTION the device manager on a dedicated,
# factory-reset Android phone (or a clean emulator) and installs the kit over USB.
# The phone never goes online for this.
#
#   powershell -File tools\provision.ps1                 # the only connected device
#   powershell -File tools\provision.ps1 -Serial emulator-5556
#
# Before running:
#   - Factory-reset the phone and finish Android's welcome screens WITHOUT adding any
#     account (no Google sign-in). Android refuses the device-manager role otherwise.
#   - Enable USB debugging (Settings > About > tap Build number 7 times > Developer options).
#   - Put companion app .apk files in tools\kit\ (Meshtastic, ATAK-CIV, Kiwix),
#     plus optionally .zim files. BASTION installs the apps itself.
#   - Release builds have no chat model (owner 2026-12-07), so no .litertlm is copied unless
#     -WithChatModel is given (debug/eval phones only): then the one model that suits the
#     phone's memory is copied, and a debug BASTION imports it when it starts.
#
# Build the kit folder first with tools\kit-build.ps1 (downloads from official sources and
# verifies every file). Add -Sd to put reference files on the phone's SD card.
param(
    [string]$Serial = '',
    [string]$Apk = '',
    [string]$Kit = (Join-Path $PSScriptRoot 'kit'),
    # Map packs built by tools\map-build.ps1. A state pack with roads replaces the same state without them.
    [string]$Maps = (Join-Path $PSScriptRoot 'maps'),
    # Put reference (.zim) files on the phone's SD card instead of its internal storage.
    [switch]$Sd,
    # Debug/eval phones only: also copy the .litertlm chat model that suits the phone's memory. Release builds
    # never use one (owner 2026-12-07); phone-check.ps1 takes the same switch.
    [switch]$WithChatModel,
    # The Guides meaning model (EmbeddingGemma 2, Apache-2.0; guide-challenge-1): the measured file, by SHA-256.
    [string]$MeaningModel = (Join-Path $HOME '.cache\bastion-models\embeddinggemma-2-740m\embeddinggemma-2-740m.litertlm')
)
$ErrorActionPreference = 'Stop'
$adb = Join-Path $env:LOCALAPPDATA 'Android\Sdk\platform-tools\adb.exe'
$pkg = 'com.bastion.terminal'
function A { if ($Serial) { & $adb -s $Serial @args } else { & $adb @args } }

$abi = ("$(A shell getprop ro.product.cpu.abi)").Trim()
if (-not $abi) { throw 'No device found. Connect the phone with USB debugging on.' }
if (-not $Apk) {
    $Apk = Join-Path $PSScriptRoot "..\android\app\build\outputs\apk\debug\app-$abi-debug.apk"
}
if (-not (Test-Path $Apk)) { throw "BASTION APK not found: $Apk  (build it: cd android; .\gradlew :app:assembleDebug)" }
Write-Host "Device ABI: $abi"

# Android only grants the device-manager role when the phone has no accounts.
$accounts = (A shell dumpsys account) -join "`n"
if ($accounts -match 'Accounts:\s*([1-9]\d*)') {
    throw "This device has $($Matches[1]) account(s). Factory-reset it and set it up without signing in, then run this again."
}

Write-Host 'Installing BASTION...'
A install -r $Apk | Select-Object -Last 1

Write-Host 'Making BASTION the device manager...'
$owners = (A shell dpm list-owners) -join ' '
if ($owners -match [regex]::Escape("$pkg/")) {
    Write-Host '  already the device manager.'
} else {
    $r = (A shell dpm set-device-owner "$pkg/.device.BastionAdmin") -join ' '
    if ($r -notmatch 'Success') { Write-Host "  $r"; throw 'Android refused the device-manager role. See the message above.' }
    Write-Host '  done.'
}

# Mesh inbox: notification access cannot be granted by a device manager, but it can over USB.
A shell cmd notification allow_listener "$pkg/$pkg.mesh.MeshInboxService" | Out-Null
Write-Host 'Mesh inbox access granted.'

if (Test-Path $Kit) {
    $media = "/sdcard/Android/media/$pkg"
    $zimDir = "$media/zim"
    if ($Sd) {
        # A removable card shows up under /storage as XXXX-XXXX.
        $card = (A shell ls /storage) | ForEach-Object { "$_".Trim() } | Where-Object { $_ -match '^[0-9A-F]{4}-[0-9A-F]{4}$' } | Select-Object -First 1
        if (-not $card) { throw 'No SD card found in the phone. Insert one, or run without -Sd.' }
        $zimDir = "/storage/$card/Android/media/$pkg/zim"
        Write-Host "Reference files go to the SD card ($card)."
    }
    A shell mkdir -p "$media/kit" "$zimDir" | Out-Null
    foreach ($f in Get-ChildItem $Kit -File -Filter '*.apk') {
        Write-Host "Kit app: $($f.Name)"; A push $f.FullName "$media/kit/$($f.Name)" | Select-Object -Last 1
    }
    # AI model: only the one that suits this phone's memory, by LocalAi.pick's rule (the largest no bigger than
    # MEMORY_SHARE of the memory, else the smallest; ModelPickTest checks the share matches). BASTION imports it
    # from its models folder when it starts, then deletes this copy. Found 12-02: the file-picker import was a chore.
    # Only with -WithChatModel (debug/eval phones): release builds have no chat model (owner 2026-12-07).
    $models = @(Get-ChildItem $Kit -File -Filter '*.litertlm' | Sort-Object Length)
    if ($models -and -not $WithChatModel) {
        Write-Host "Chat model: not copied (release builds have none; use -WithChatModel for a debug/eval phone)."
    }
    if ($models -and $WithChatModel) {
        $memKb = [long](("$(A shell grep MemTotal /proc/meminfo)") -replace '\D', '')
        $share = 0.35
        $fit = @($models | Where-Object { $_.Length -le $memKb * 1024 * $share })
        $m = if ($fit) { $fit[-1] } else { $models[0] }
        Write-Host ("AI model: {0} (suits this phone's {1:N1} GB of usable memory; BASTION imports it on start)" -f $m.Name, ($memKb / 1MB))
        A shell mkdir -p "$media/models" | Out-Null
        A push $m.FullName "$media/models/$($m.Name)" | Select-Object -Last 1
    }
    # Library (owner 2026-12-04, library rebuild step 5): the ZIMs and documents of the old kit (tools\kit) and the
    # new library (tools\kit\library), by one plan: tools\kb-research\phone_kit.py puts government documents in
    # docs\, the others in docs\reference\ (REFERENCE tier), lists superseded editions in docs\retired.json, and
    # renames each file into place only after its SHA-256 matches on the phone, so a stopped copy resumes.
    # BASTION adds the documents to its library when it starts.
    $phoneKit = Join-Path $PSScriptRoot 'kb-research\phone_kit.py'
    python -I $phoneKit plan
    if ($LASTEXITCODE) { throw 'phone_kit.py could not plan the library.' }
    $pushArgs = @('push')
    if ($Sd) { $pushArgs += '--sd' }
    if ($Serial) { $pushArgs += @('--serial', $Serial) }
    python -I -u $phoneKit @pushArgs
    if ($LASTEXITCODE) { throw 'Some library files did not copy (listed above). Run provision again: it resumes.' }
} else {
    Write-Host "No kit folder at $Kit - skipping companion apps."
}
if (Test-Path $Maps) {
    $mapDir = "/sdcard/Android/media/$pkg/maps"
    A shell mkdir -p "$mapDir" | Out-Null
    $packs = Get-ChildItem $Maps -File -Filter '*.bmap' | Where-Object { $_.BaseName -notmatch '^roadtest|roadsonly$' }
    foreach ($f in $packs) {
        # Skip state-xx.bmap when state-xx-roads.bmap is there: the phone would draw the same state twice.
        if ($packs.BaseName -contains "$($f.BaseName)-roads") { continue }
        Write-Host "Map pack: $($f.Name)"; A push $f.FullName "$mapDir/$($f.Name)" | Select-Object -Last 1
    }
} else {
    Write-Host "No map folder at $Maps - skipping map packs."
}
# Speech model for push-to-talk (owner 2026-12-01, Vosk): kit\speech\<model folder> -> BASTION's speech folder.
# Only unpacked model folders (with am\final.mdl) are copied; the .zip the kit keeps for its checksum is not.
$speech = Join-Path $Kit 'speech'
if (Test-Path $speech) {
    foreach ($m in Get-ChildItem $speech -Directory | Where-Object { Test-Path (Join-Path $_.FullName 'am\final.mdl') }) {
        Write-Host "Speech model: $($m.Name)"
        A shell mkdir -p "/sdcard/Android/media/$pkg/speech" | Out-Null
        A push $m.FullName "/sdcard/Android/media/$pkg/speech/" | Select-Object -Last 1
    }
}

# Guides meaning search (guide-challenge-1 hybrid): the measured EmbeddingGemma 2 file -> BASTION's embedding folder.
# Opened in place by path, never imported or downloaded by the app; without it Guides use word search and say so.
$meaningSha = 'e7a8a2204b91e0f96e92960e84a09a89212e1633dcb7575a9bf3378b4df77f4c'
if (Test-Path $MeaningModel) {
    if ((Get-FileHash -Algorithm SHA256 $MeaningModel).Hash.ToLower() -ne $meaningSha) {
        Write-Warning "Meaning model at $MeaningModel is not the measured file (SHA-256) - not copied."
    } else {
        Write-Host "Meaning model: $(Split-Path $MeaningModel -Leaf)"
        A shell mkdir -p "/sdcard/Android/media/$pkg/embedding" | Out-Null
        A push $MeaningModel "/sdcard/Android/media/$pkg/embedding/" | Select-Object -Last 1
    }
} else {
    Write-Host "No meaning model at $MeaningModel - Guides will use word search only."
}

# Files pushed over adb are not in Android's media index until it rescans, so the file picker
# would not show them.
A shell content call --uri content://media/ --method scan_volume --arg external_primary | Out-Null
A shell am start -n "$pkg/.MainActivity" | Out-Null
Write-Host ''
Write-Host 'Done. On the phone: BASTION > Home > Device manager > "Install kit apps", then "Apply setup".'
