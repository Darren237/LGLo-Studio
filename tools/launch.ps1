param([ValidateSet('build','test','compile','explore')][string]$Task)
$ErrorActionPreference = 'Stop'
$compiler = Get-Command gcc -ErrorAction SilentlyContinue
$python = $env:LGLO_PYTHON
if (!$python -and $compiler) {
    $nearby = Join-Path (Split-Path $compiler.Source) 'python.exe'
    if (Test-Path -LiteralPath $nearby) { $python = $nearby }
}
if (!$python) { $python = 'python' }
$env:PYTHONUTF8 = '1'
& $python (Join-Path $PSScriptRoot "$Task.py") @args
if ($LASTEXITCODE -ne 0) { throw "LGLo $Task : code $LASTEXITCODE" }
