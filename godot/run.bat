@echo off
rem Launch DOM 7 prototype with Godot 4.8.
rem Edit GODOT below if your Godot is installed in another place (or put it on PATH as "godot").
set "GODOT=C:\Users\Adolf\AppData\Local\Microsoft\WinGet\Packages\GodotEngine.GodotEngine_Microsoft.Winget.Source_8wekyb3d8bbwe\Godot_v4.8-stable_win64.exe"
where godot >nul 2>nul
if %errorlevel%==0 (
  start "" godot --path "%~dp0"
  exit /b
)
if exist "%GODOT%" (
  start "" "%GODOT%" --path "%~dp0"
  exit /b
)
echo Godot 4.8 not found. Install Godot 4.8 or open project.godot in the editor.
pause
