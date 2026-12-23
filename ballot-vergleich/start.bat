@echo off
rem Startet das Vergleichstool mit Speicherfunktion (Python 3 noetig)
chcp 65001 >nul
cd /d "%~dp0"
set PYTHONUTF8=1
set PYTHONDONTWRITEBYTECODE=1
where py >nul 2>nul
if errorlevel 1 (python tools\server.py %*) else (py -3 tools\server.py %*)
if errorlevel 1 pause
