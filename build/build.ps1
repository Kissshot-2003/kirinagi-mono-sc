# 一键构建雾栀等宽新黑：入口委托给 build/build.py，便于 Windows / macOS / Linux 复用同一流程。
# 用法：.\build\build.ps1 [--styles Regular Medium Bold] [--skip-package] [--skip-specimen]
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
Push-Location $root
try {
    python build/build.py @args
    if ($LASTEXITCODE -ne 0) {
        exit $LASTEXITCODE
    }
}
finally {
    Pop-Location
}
