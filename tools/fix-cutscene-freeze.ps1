<#
.SYNOPSIS
    Rebuilds the v0.9.5 cutscenes that freeze a real 3DS at the end of playback.

.DESCRIPTION
    Thirteen of the twenty movies shipped in v0.9.5 lost one video frame when they were
    re-encoded, which leaves an odd stored-frame count. The movies use layout 0 (3D
    interleaved, left eye first), so stored frames must come in left/right pairs: an odd
    count means the last pair is incomplete and the game's player hangs at the end of the
    cutscene, with the top screen going black.

    This script re-exports each affected movie losslessly and encodes it again using the
    untouched Japanese movie as the reference, which restores the original frame count and
    audio packet cadence. The English subtitles are burned into the picture, so they survive
    the round trip unchanged.

    Verified on a real 3DS with Luma3DS: all twenty cutscenes now play to the end.

.PARAMETER Original
    Folder holding the untouched Japanese movies, dumped from the game's RomFS
    (GodMode9: mount the title's .app, then romfs\Movie -> "Copy to 0:/gm9/out").

.PARAMETER Patched
    The patch's romfs\Movie folder, holding the subtitled movies to repair.

.PARAMETER Output
    Where the rebuilt movies are written.

.PARAMETER Quality
    Key-frame quantiser. 21 keeps the video bitrate within a few percent of the original,
    which is the safest choice for the player's streaming buffers. Lower values overshoot it.

.PARAMETER PredictedQuality
    Predicted-frame quantiser.

.EXAMPLE
    .\fix-cutscene-freeze.ps1 -Original D:\gm9\out\Movie -Patched D:\patch\romfs\Movie -Output D:\fixed

.NOTES
    Requires MoflexTool 1.0.0 or later (https://github.com/koori0831/MoflexTool) and FFmpeg,
    both reachable on PATH or passed explicitly.
#>

[CmdletBinding()]
param(
    [Parameter(Mandatory)] [string]$Original,
    [Parameter(Mandatory)] [string]$Patched,
    [Parameter(Mandatory)] [string]$Output,
    [string]$Moflex = 'moflex',
    [string]$Work = (Join-Path $env:TEMP 'fabstyle-cutscene-fix'),
    [ValidateRange(12, 63)]  [int]$Quality = 21,
    [ValidateRange(12, 161)] [int]$PredictedQuality = 25
)

$ErrorActionPreference = 'Stop'

# The thirteen movies that lost a frame. The other seven are already correct
# and must be shipped untouched.
$Broken = @(
    '3DS_FAB_OP'
    'EV01_10_01'
    'EV01_11_01_LV1'
    'EV01_11_01_LV2'
    'EV01_11_01_LV3'
    'EV01_11_01_LV4'
    'EV02_01_01'
    'EV04_01_01_cls'
    'EV04_01_01_mdn'
    'EV04_15_01'
    'EV05_11_01'
    'EV05_11_02'
    'EV07_06_01'
)

function Get-StoredFrameCount {
    param([string]$Path)
    $info = (& $Moflex info $Path 2>&1) -join "`n"
    $match = [regex]::Match($info, 'Video.*?packets=(\d+)', 'Singleline')
    if (-not $match.Success) { throw "Could not read the frame count of $Path" }
    return [int]$match.Groups[1].Value
}

foreach ($folder in @($Original, $Patched)) {
    if (-not (Test-Path -LiteralPath $folder)) { throw "Folder not found: $folder" }
}
New-Item -ItemType Directory -Force -Path $Output, $Work | Out-Null

$report = @()
$index = 0

foreach ($name in $Broken) {
    $index++
    $source    = Join-Path $Patched  "$name.moflex"
    $reference = Join-Path $Original "$name.moflex"
    $scratch   = Join-Path $Work     "$name.avi"
    $target    = Join-Path $Output   "$name.moflex"

    foreach ($file in @($source, $reference)) {
        if (-not (Test-Path -LiteralPath $file)) { throw "Missing input: $file" }
    }

    Write-Host "[$index/$($Broken.Count)] $name"

    & $Moflex export-video $source $scratch | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "export-video failed on $name" }

    # --pcm is required: these movies are pcm_s16le, but --like alone falls back to
    # IMA-ADPCM, which would make the Japanese voices lossy for no reason.
    & $Moflex encode $scratch -o $target --like $reference --sbs --pcm -q $Quality --pq $PredictedQuality | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "encode failed on $name" }

    Remove-Item -LiteralPath $scratch -Force -ErrorAction SilentlyContinue

    $expected = Get-StoredFrameCount $reference
    $actual   = Get-StoredFrameCount $target

    $report += [pscustomobject]@{
        Movie    = $name
        Expected = $expected
        Actual   = $actual
        Even     = ($actual % 2 -eq 0)
        Status   = if ($actual -eq $expected -and $actual % 2 -eq 0) { 'ok' } else { 'FAILED' }
    }
}

$report | Format-Table -AutoSize

$failed = @($report | Where-Object Status -eq 'FAILED')
if ($failed.Count -gt 0) {
    throw "$($failed.Count) movie(s) did not come out with the expected frame count."
}

Write-Host "All $($report.Count) movies match the original frame count and are even."
Write-Host "Copy them over romfs\Movie, keeping the seven untouched movies as they are."
