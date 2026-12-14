@echo off
rem Shorts toolkit entry point on Windows (same as ./sk on macOS/Linux). Usage: sk help
setlocal
set PYTHONUTF8=1
pushd "%~dp0"
".venv\Scripts\python.exe" -W ignore -m shortkit.cli %*
set RC=%ERRORLEVEL%
popd
exit /b %RC%
