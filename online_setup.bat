@echo off
chcp 65001 >nul
title World Pulse - Online Setup (GitHub Pages)
cd /d "%~dp0"

set REPO=world-pulse-news
set GITEXE=C:\Program Files\Git\cmd\git.exe
if not exist "%GITEXE%" set GITEXE=git
set GH=%~dp0tools\gh.exe
if not exist "%GH%" set GH=C:\Program Files\GitHub CLI\gh.exe

echo ============================================
echo  World Pulse - free online setup
echo ============================================
echo.

if not exist "%GH%" (
  echo GitHub CLI not found. Get it from https://cli.github.com then rerun this file.
  pause
  exit /b
)

echo.
echo 1^) Sign in to GitHub (browser will open)
"%GH%" auth login
if errorlevel 1 goto fail

echo.
echo 2^) Prepare local git repository
if exist ".git" (
  echo Git repo already exists - skipping init.
) else (
  "%GITEXE%" init -b main
)
"%GITEXE%" config user.name "world-pulse-bot"
"%GITEXE%" config user.email "world-pulse-bot@users.noreply.github.com"
"%GITEXE%" add .
"%GITEXE%" commit -m "Initial World Pulse site"

echo.
echo 3^) Create public repo and upload the site
"%GH%" repo create %REPO% --public --source=. --remote=origin --push
if errorlevel 1 (
  echo Repo may already exist. Trying a normal push...
  "%GITEXE%" push -u origin main
)
if errorlevel 1 goto fail

echo.
echo 4^) Open GitHub Pages settings
"%GH%" api user -q .login > "%TEMP%\wp_user.txt"
set /p USER= < "%TEMP%\wp_user.txt"
start "" "https://github.com/%USER%/%REPO%/settings/pages"

echo.
echo ============================================
echo  Almost done. In the browser click:
echo  Build and deployment ^> Source
echo  Deploy from a branch ^> main / root ^> Save
echo.
echo  Your site will be:
echo  https://%USER%.github.io/%REPO%/
echo ============================================
echo.
echo Updates will run every 10 minutes by themselves.
pause
exit /b

:fail
echo Something failed. Check the message above and run this file again.
pause
