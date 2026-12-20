param([Parameter(Mandatory=$true)][string]$Path)
# Sends a python script into the already opened Blender (via live_bridge.py) and waits for result.
$live = Join-Path (Split-Path -Parent $PSScriptRoot) 'live'
$tmp  = Join-Path $live '_cmd_tmp.py'
$cmd  = Join-Path $live '_cmd.py'
$log  = Join-Path $live '_log.txt'
Copy-Item -LiteralPath $Path -Destination $tmp -Force
if (Test-Path $log) { Remove-Item $log -Force }
Move-Item -LiteralPath $tmp -Destination $cmd -Force
$deadline = (Get-Date).AddSeconds(120)
while ((Get-Date) -lt $deadline) {
    Start-Sleep -Milliseconds 250
    if ((Test-Path $log) -and ((Get-Item $log).Length -gt 0)) {
        Start-Sleep -Milliseconds 200
        $txt = Get-Content $log -Raw -Encoding UTF8
        if ($txt -match '\]\s+(OK|ERROR)') { break }
    }
}
$hb = Join-Path $live '_heartbeat.txt'
if (Test-Path $hb) {
    $age = ((Get-Date) - (Get-Item $hb).LastWriteTime).TotalSeconds
    if ($age -gt 5) { "WARNING: heartbeat is stale ($([math]::Round($age,1))s) - Blender may be closed" }
}
if (Test-Path $log) { Get-Content $log -Encoding UTF8 } else { 'NO LOG - Blender may be closed' }
