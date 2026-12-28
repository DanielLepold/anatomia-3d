@echo off
rem Dupla kattintas: elinditja a 3D anatomiat a sajat gepeden. Leallitas: zard be ezt az ablakot.
title 3D anatomia
set "D=%~dp0"
if exist "%~dp0program\szerver.ps1" set "D=%~dp0program\"
if not exist "%D%szerver.ps1" (
  echo Elobb csomagold ki a teljes zip fajlt, es onnan inditsd el.
  pause
  exit /b 1
)
powershell -NoProfile -ExecutionPolicy Bypass -File "%D%szerver.ps1"
if errorlevel 1 pause
