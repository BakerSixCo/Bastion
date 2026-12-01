# Run BASTION's on-device evals unattended on a set-up phone (or emulator), one after another.
#
#   powershell -File tools\device-evals.ps1 -Serial <S24-serial>
#
# Safe on a set-up phone: installs with -r (never uninstalls), runs each class with am instrument (CLAUDE.md "Running
# instrumented tests"), and the eval classes use isolated stores. BASTION restarts while it runs: don't use the app.
# Keeps the screen awake on USB while it runs and puts the setting back at the end.
# Results: tools\device-evals\<serial>-<time>\ (instrument output, logcat per class, checked-answer jsonl, summary.txt).
param(
    [Parameter(Mandatory)] [string]$Serial,
    [string[]]$Classes = @('data.RetrievalEvalTest', 'ai.ZimRetrievalEvalTest', 'ai.RadioCardEvalTest', 'ai.CheckedAnswerEvalTest'),
    [string]$Questions = 'questions-v2.json'
)
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$adb = Join-Path $env:LOCALAPPDATA 'Android\Sdk\platform-tools\adb.exe'
function A { & $adb -s $Serial @args }
$out = Join-Path $root ("tools\device-evals\{0}-{1}" -f $Serial, (Get-Date -Format 'MMdd-HHmm'))
New-Item -ItemType Directory -Force $out | Out-Null
function Log([string]$m) { $line = "$(Get-Date -Format 'HH:mm:ss') $m"; Write-Host $line; Add-Content (Join-Path $out 'summary.txt') $line }

$apk = Get-ChildItem (Join-Path $root 'android\app\build\outputs\apk\debug') -Filter '*arm64*.apk' | Select-Object -First 1
if ((A shell getprop ro.product.cpu.abi).Trim() -ne 'arm64-v8a') { $apk = Get-ChildItem (Join-Path $root 'android\app\build\outputs\apk\debug') -Filter '*x86_64*.apk' | Select-Object -First 1 }
$testApk = Join-Path $root 'android\app\build\outputs\apk\androidTest\debug\app-debug-androidTest.apk'
Log "app $($apk.Name) $((Get-FileHash $apk.FullName).Hash.Substring(0,12).ToLower()); test APK $((Get-FileHash $testApk).Hash.Substring(0,12).ToLower())"
A install -r $apk.FullName | Out-Null
A install -r -t $testApk | Out-Null

# Inputs: radio cards (all card files, drafts included) and both radio corpora; the checked-answer question file.
$cards = Get-ChildItem (Join-Path $root 'tools\knowledge\cards') -Filter *.json | Sort-Object Name |
    ForEach-Object { Get-Content -LiteralPath $_.FullName -Encoding UTF8 -Raw }
$staged = Join-Path $out 'bastion-radio-cards.json'
[IO.File]::WriteAllText($staged, '{"cards":[' + ($cards -join ',') + ']}', [Text.UTF8Encoding]::new($false))
A push $staged /data/local/tmp/bastion-radio-cards.json | Out-Null
A push (Join-Path $root 'tools\model-eval\radio-questions.json') /data/local/tmp/bastion-radio-questions.json | Out-Null
A push (Join-Path $root 'tools\model-eval\radio-questions-holdout.json') /data/local/tmp/bastion-radio-questions-holdout.json | Out-Null
$media = '/sdcard/Android/media/com.bastion.terminal'
A push (Join-Path $root "tools\model-eval\$Questions") "$media/$Questions" | Out-Null

$stay = (A shell settings get global stay_on_while_plugged_in).Trim()
A shell svc power stayon usb
try {
    foreach ($c in $Classes) {
        $name = $c.Split('.')[-1]
        Log "start $name"
        A logcat -c
        $extra = if ($name -eq 'CheckedAnswerEvalTest') { @('-e', 'questions', $Questions) } else { @() }
        $result = A shell am instrument -w -r @extra -e class "com.bastion.terminal.$c" com.bastion.terminal.test/androidx.test.runner.AndroidJUnitRunner
        $result | Set-Content (Join-Path $out "$name-instrument.txt") -Encoding utf8
        A logcat -d -s RetrievalEval:I ZimEval:I RadioEval:I CheckedEval:I TestRunner:* | Set-Content (Join-Path $out "$name-logcat.txt") -Encoding utf8
        $codes = ($result | Select-String 'INSTRUMENTATION_STATUS_CODE: (-?\d+)' | ForEach-Object { $_.Matches[0].Groups[1].Value }) -join ','
        $tail = ($result | Select-String '^(OK|FAILURES|Tests run)' | ForEach-Object { $_.Line }) -join ' '
        Log "end $name : $tail (status codes $codes; -3 = skipped by assumption, -2 = failure)"
    }
    $jsonl = "$media/checked-$($Questions -replace '\.json$','').jsonl"
    try { A pull $jsonl (Join-Path $out (Split-Path $jsonl -Leaf)) | Out-Null } catch { Log "no checked-answer results to pull" }
} finally {
    A shell settings put global stay_on_while_plugged_in $stay
    Log "done; stay-awake setting restored to $stay"
}
