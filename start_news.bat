@echo off
chcp 65001 >nul
title World Pulse - News Site
cd /d "%~dp0"

set PORT=8765
where pythonw >nul 2>nul
if %errorlevel%==0 (
  set PY=pythonw
) else (
  set PY=python
)

echo Starting World Pulse...
echo Site: http://localhost:%PORT%
echo Updater: checks news every 10 minutes, in the background.
echo.

rem 1) Background updater (no console window)
start "WorldPulse-Updater" /B "%PY%" "%~dp0auto_update.py"

rem 2) First fetch right now, so the site is never empty
start "WorldPulse-FirstFetch" /B "%PY%" "%~dp0fetch_news.py"

rem 3) Local web server for the site
start "WorldPulse-Server" /B "%PY%" -m http.server %PORT% --bind 127.0.0.1 --directory "%~dp0."

timeout /t 6 /nobreak >nul
start "" "http://localhost:%PORT%"
echo Done. You can close this window - the site keeps updating.
timeout /t 5
