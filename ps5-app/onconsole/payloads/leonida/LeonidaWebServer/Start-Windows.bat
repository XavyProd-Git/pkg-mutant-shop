@echo off
title Leonida Web Server
cd /d "%~dp0"
where node >nul 2>nul
if errorlevel 1 (
  echo Node.js is not installed. Install the LTS version from https://nodejs.org and start this file again.
  pause
  exit /b 1
)
:run
node server.mjs
if errorlevel 2 (
  echo.
  echo The server could not start. Read the message above.
  pause
  exit /b 1
)
echo.
echo The server stopped. Starting it again in 3 seconds. Close this window to quit.
timeout /t 3 >nul
goto run
