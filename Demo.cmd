@echo off
setlocal
cd /d "%~dp0"
echo [1/3] Analyse du programme de factorielle et generation du code natif
if not defined LGLO_PYTHON for %%G in (gcc.exe) do if not "%%~$PATH:G"=="" for %%P in ("%%~$PATH:G") do if exist "%%~dpPpython.exe" set "LGLO_PYTHON=%%~dpPpython.exe"
if not defined LGLO_PYTHON set "LGLO_PYTHON=python"
"%LGLO_PYTHON%" tools\compile.py examples\factorielle.lglo
if errorlevel 1 goto failure
echo [2/3] Execution de factorielle^(5^) - resultat attendu 120
build\programs\factorielle.exe
if errorlevel 1 goto failure
echo [3/3] Un retour manquant doit etre refuse
build\lglo.exe examples\retour_incomplet.lglo
if not "%errorlevel%"=="1" goto failure
echo.
echo Demonstration terminee. Ouvrez docs\Explorateur.html pour parcourir les arbres.
if not "%~1"=="--test" pause
exit /b 0
:failure
echo Echec de la demonstration.
if not "%~1"=="--test" pause
exit /b 1
