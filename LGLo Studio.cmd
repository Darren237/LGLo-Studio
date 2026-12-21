@echo off
setlocal
cd /d "%~dp0"
if not defined LGLO_PYTHON for %%G in (gcc.exe) do if not "%%~$PATH:G"=="" for %%P in ("%%~$PATH:G") do if exist "%%~dpPpython.exe" set "LGLO_PYTHON=%%~dpPpython.exe"
if not defined LGLO_PYTHON set "LGLO_PYTHON=python"
"%LGLO_PYTHON%" tools\studio.py %*
if errorlevel 1 pause
