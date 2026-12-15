@echo off
setlocal
cd /d "%~dp0"
if not defined WHITESCROLL_CONFIG set "WHITESCROLL_CONFIG=machine.json"
if not defined WHITESCROLL_PYTHON (
    for /f "usebackq delims=" %%P in (`powershell.exe -NoProfile -NonInteractive -Command "$ErrorActionPreference='Stop'; $cfg=ConvertFrom-Json -InputObject (Get-Content -LiteralPath $env:WHITESCROLL_CONFIG -Raw -Encoding UTF8); $p=$cfg.paths.python; if ($p -isnot [string] -or [string]::IsNullOrWhiteSpace($p) -or $p.IndexOfAny([char[]]@(34,13,10)) -ge 0) {throw 'Invalid paths.python'}; $p"`) do set "WHITESCROLL_PYTHON=%%P"
    if not defined WHITESCROLL_PYTHON exit /b 1
)
if not exist "%WHITESCROLL_PYTHON%" set "WHITESCROLL_PYTHON=python"
if /i "%~1"=="mcp" goto mcp
if /i "%~1"=="prepare" goto prepare
if /i "%~1"=="kokoro" goto kokoro
if /i "%~1"=="dependencies" goto dependencies
"%WHITESCROLL_PYTHON%" -B -m src.server %*
exit /b %errorlevel%
:mcp
"%WHITESCROLL_PYTHON%" -B -m src.mcp_stdio
exit /b %errorlevel%
:prepare
"%WHITESCROLL_PYTHON%" -B -m src.model_cache
exit /b %errorlevel%
:kokoro
if not exist tmp mkdir tmp
set "TEMP=%CD%\tmp"
set "TMP=%TEMP%"
"%WHITESCROLL_PYTHON%" -B -m pip install --disable-pip-version-check --only-binary=:all: --no-compile --upgrade --target .venv\whitescroll sherpa-onnx==1.13.8
if not "%errorlevel%"=="0" exit /b %errorlevel%
"%WHITESCROLL_PYTHON%" -B -m src.kokoro
exit /b %errorlevel%
:dependencies
"%WHITESCROLL_PYTHON%" -B -m pip install --only-binary=:all: --no-compile --upgrade --target .venv\whitescroll -r requirements.txt
exit /b %errorlevel%
