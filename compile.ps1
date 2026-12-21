param(
    [Parameter(Mandatory,Position=0)][string]$Source,
    [string]$Output
)
$ErrorActionPreference = 'Stop'
$launcher = Join-Path $PSScriptRoot 'tools/launch.ps1'
if ($Output) {
    & $launcher compile $Source '-o' $Output
} else {
    & $launcher compile $Source
}
