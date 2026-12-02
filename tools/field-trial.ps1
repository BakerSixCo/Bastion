# Field trial helper (gap plan section 6). Run with Windows PowerShell 5.1 or later.
#
#   .\tools\field-trial.ps1 -Before -Serial <S24-serial>     # at home, phone on USB, just before leaving
#   .\tools\field-trial.ps1 -After  -Serial <S24-serial>     # back at the PC
#
# Before: records the phone, the BASTION build, the clock offset to this PC, battery and airplane mode, then resets
# battery and frame statistics so the trial starts from zero. After: pulls battery statistics, frame statistics, the
# Phone check report (with Android's record of app exits) and the battery level, and prints the drain per hour.
# Never pulls message text, notes, the casualty log or position history (CLAUDE.md privacy). Output goes to
# android/build/field-trial/<date>/ (not committed); copy the numbers into docs/status.md, labelled by phone.
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)][string]$Serial,
    [switch]$Before,
    [switch]$After
)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
if ($Before -eq $After) { throw 'Say -Before or -After.' }

$repo = Split-Path -Parent $PSScriptRoot
$adb = Join-Path $env:LOCALAPPDATA 'Android\Sdk\platform-tools\adb.exe'
if (-not (Test-Path $adb)) { $adb = 'adb' }
$package = 'com.bastion.terminal'
$day = Get-Date -Format 'yyyy-MM-dd'
$out = Join-Path $repo "android\build\field-trial\$day"
New-Item -ItemType Directory -Force -Path $out | Out-Null
$stateFile = Join-Path $out "$Serial-before.json"

function Invoke-Phone([string[]]$Arguments) {
    # Windows PowerShell 5.1 turns native stderr into errors under 'Stop'; judge adb by its exit code only.
    $saved = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    try {
        $text = (& $adb -s $Serial @Arguments 2>&1 | ForEach-Object { $_.ToString() }) -join "`n"
        if ($LASTEXITCODE -ne 0) { throw "adb $($Arguments -join ' ') failed: $text" }
        return $text.Trim()
    } finally { $ErrorActionPreference = $saved }
}

function Get-Battery {
    $b = Invoke-Phone @('shell', 'dumpsys', 'battery')
    $level = [int](([regex]::Match($b, 'level: (\d+)')).Groups[1].Value)
    $plugged = $b -match '(AC|USB|Wireless) powered: true'
    $temp = [double](([regex]::Match($b, 'temperature: (\d+)')).Groups[1].Value) / 10
    return [ordered]@{ level = $level; plugged = $plugged; temperatureC = $temp }
}

$devState = (Invoke-Phone @('get-state'))
if ($devState -ne 'device') { throw "Phone $Serial is not ready ($devState)." }
$model = Invoke-Phone @('shell', 'getprop', 'ro.product.model')
$pkg = Invoke-Phone @('shell', 'dumpsys', 'package', $package)
$versionCode = ([regex]::Match($pkg, 'versionCode=(\d+)')).Groups[1].Value
$debuggable = $pkg -match 'flags=\[[^\]]*DEBUGGABLE'
$phoneEpoch = [long](Invoke-Phone @('shell', 'date', '+%s'))
$pcEpoch = [DateTimeOffset]::UtcNow.ToUnixTimeSeconds()

if ($Before) {
    $airplane = Invoke-Phone @('shell', 'settings', 'get', 'global', 'airplane_mode_on')
    $state = [ordered]@{
        serial = $Serial; model = $model; versionCode = $versionCode; debuggable = $debuggable
        pcCommit = (git -C $repo rev-parse --short HEAD); startedUtc = (Get-Date).ToUniversalTime().ToString('o')
        clockOffsetSeconds = $phoneEpoch - $pcEpoch; airplaneMode = ($airplane -eq '1'); battery = Get-Battery
    }
    Invoke-Phone @('shell', 'dumpsys', 'batterystats', '--reset') | Out-Null
    Invoke-Phone @('shell', 'dumpsys', 'gfxinfo', $package, 'reset') | Out-Null
    $state | ConvertTo-Json -Depth 4 | Set-Content -Encoding UTF8 -Path $stateFile
    Write-Host "[$model] BASTION versionCode $versionCode, build commit on this PC $($state.pcCommit)"
    if ($debuggable) { Write-Host '[WARN] BASTION is a debug build: field numbers should come from a release build (gap plan 6).' }
    if (-not $state.airplaneMode) { Write-Host '[WARN] Airplane mode is off: the trial is meant to run in airplane mode (Bluetooth back on).' }
    if ([math]::Abs($state.clockOffsetSeconds) -gt 5) { Write-Host "[WARN] Phone clock is off by $($state.clockOffsetSeconds) s." }
    Write-Host "[OK] Battery $($state.battery.level)%, statistics reset. Saved $stateFile"
    Write-Host 'Unplug now. Print docs/field-trial-form.md for the notes taken in the field.'
    exit 0
}

if (-not (Test-Path $stateFile)) { throw "No -Before record for $Serial today ($stateFile)." }
$start = Get-Content -Raw $stateFile | ConvertFrom-Json
$battery = Get-Battery
Invoke-Phone @('shell', 'dumpsys', 'batterystats', '--checkin') | Set-Content -Encoding UTF8 (Join-Path $out "$Serial-batterystats.txt")
Invoke-Phone @('shell', 'dumpsys', 'gfxinfo', $package) | Set-Content -Encoding UTF8 (Join-Path $out "$Serial-gfxinfo.txt")
$report = '/sdcard/Android/media/com.bastion.terminal/device-check/device-check.json'
$saved = $ErrorActionPreference; $ErrorActionPreference = 'Continue'
& $adb -s $Serial pull $report (Join-Path $out "$Serial-device-check.json") 2>&1 | Out-Null
$pulled = $LASTEXITCODE -eq 0
$ErrorActionPreference = $saved
$hours = ((Get-Date).ToUniversalTime() - [DateTime]::Parse($start.startedUtc).ToUniversalTime()).TotalHours
$used = [int]$start.battery.level - $battery.level
$rate = [math]::Round($used / [math]::Max($hours, 0.01), 1)
Write-Host ("[$model] Away $([math]::Round($hours, 2)) h; battery $($start.battery.level)% -> $($battery.level)% " +
    "($rate%/h), $($battery.temperatureC) C now.")
if ($battery.plugged) { Write-Host '[WARN] The phone is charging now: unplug before -After for a clean battery reading.' }
if (-not $pulled) { Write-Host '[INFO] No Phone check report: open Settings > Phone check > Save report first to get the exit record.' }
Write-Host "Saved battery and frame statistics in $out (no message text)."
