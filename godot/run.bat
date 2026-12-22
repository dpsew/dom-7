@echo off
rem Launch DOM 7 prototype with Godot 4.8.
rem IMPORTANT: Godot keeps its asset import cache in godot\.godot (not stored in git).
rem After "git pull" the cache is stale, so this script runs a headless reimport first
rem (new house .glb, lift sounds, NPC sprites etc. appear only after reimport).
rem Edit GODOT below if Godot is installed in another place (or put it on PATH as "godot",
rem or set the GODOT environment variable to your Godot_v4.8-stable_win64.exe).
setlocal
if not defined GODOT set "GODOT=C:\Users\Adolf\AppData\Local\Microsoft\WinGet\Packages\GodotEngine.GodotEngine_Microsoft.Winget.Source_8wekyb3d8bbwe\Godot_v4.8-stable_win64.exe"
set "GAME=%~dp0."

where godot >nul 2>nul
if %errorlevel%==0 (
  echo Importing assets, please wait...
  godot --headless --path "%GAME%" --import >nul 2>nul
  start "" godot --path "%GAME%"
  exit /b
)
if exist "%GODOT%" (
  echo Importing assets, please wait...
  "%GODOT%" --headless --path "%GAME%" --import >nul 2>nul
  start "" "%GODOT%" --path "%GAME%"
  exit /b
)
echo Godot 4.8 not found. Install Godot 4.8, put it on PATH as "godot", or edit GODOT in run.bat.
echo Or just open godot\project.godot in the Godot editor and press F5.
pause
