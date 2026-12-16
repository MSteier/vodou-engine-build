# Runs the compiler until it finishes or the stage runs out of time.
#
# Ninja keeps a record of every finished piece. If it is stopped partway, the
# next run skips what is done and redoes only the pieces that were in progress.
# That is what lets a 20-hour build fit into 6-hour jobs.
param(
  [Parameter(Mandatory)] [string] $BuildDir,
  [Parameter(Mandatory)] [datetimeoffset] $StopAt,
  [int] $Jobs = 4
)
$ErrorActionPreference = 'Stop'

$left = $StopAt - [datetimeoffset]::UtcNow
if ($left.TotalMinutes -lt 1) { throw "No time left to compile in this stage" }
Write-Host ("Compiling for up to {0:N0} minutes" -f $left.TotalMinutes)

$env:NINJA_STATUS = '[%f/%t %es] '
$ninja = (Get-Command ninja).Source
$p = Start-Process $ninja -ArgumentList '-C', $BuildDir, '-j', $Jobs -NoNewWindow -PassThru
$null = $p.Handle   # Needed so ExitCode can be read later.

if ($p.WaitForExit([int][math]::Min($left.TotalMilliseconds, [int]::MaxValue))) {
  if ($p.ExitCode -ne 0) { throw "Compile error: ninja exited with code $($p.ExitCode)" }
  Write-Host "Compile finished"
  $done = 'true'
} else {
  Write-Host "Time is up. Stopping here; the next stage continues."
  $p.Kill($true)   # Stops ninja and everything it started.
  $p.WaitForExit()
  Start-Sleep -Seconds 5
  $done = 'false'
}
if ($env:GITHUB_OUTPUT) { "done=$done" | Add-Content $env:GITHUB_OUTPUT }
exit 0
