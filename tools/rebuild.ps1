# Full rebuild of DOM 7 assets:
#   textures/posters/notes/audio -> Blender scene (.blend) -> .glb for Godot -> Godot import.
# Requirements: Python 3 (numpy, pillow), Blender 4.5 LTS, Godot 4.8.
# If your apps are installed elsewhere, pass -Python / -Blender / -Godot paths.
param(
    [string]$Python  = "python",
    [string]$Blender = "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe",
    [string]$Godot   = "C:\Users\Adolf\AppData\Local\Microsoft\WinGet\Packages\GodotEngine.GodotEngine_Microsoft.Winget.Source_8wekyb3d8bbwe\Godot_v4.8-stable_win64_console.exe"
)
$ErrorActionPreference = "Stop"
$game    = Split-Path -Parent $PSScriptRoot
$scripts = Join-Path $game "blender\scripts"
$blend   = Join-Path $game "blender\locations\dom_stalinka.blend"
$glb     = Join-Path $game "godot\assets\house\dom_stalinka.glb"

Write-Host "[1/6] Textures (gen_textures.py)..."
& $Python (Join-Path $scripts "gen_textures.py")
Write-Host "[2/6] Posters and border (gen_posters.py, gen_dota_posters.py)..."
& $Python (Join-Path $scripts "gen_posters.py")
& $Python (Join-Path $scripts "gen_dota_posters.py")
Write-Host "[3/6] Notes, NPC sprites, textures and normal maps (gen_notes_klava.py, gen_npc.py)..."
& $Python (Join-Path $scripts "gen_notes_klava.py")
& $Python (Join-Path $scripts "gen_npc.py")
& $Python (Join-Path $scripts "gen_normals.py")
Write-Host "[4/6] Audio (gen_audio.py)..."
& $Python (Join-Path $scripts "gen_audio.py")
Write-Host "[5/6] Blender scene build + GLB export..."
& $Blender -b --factory-startup --python (Join-Path $scripts "test_build.py")
& $Blender -b $blend --python (Join-Path $scripts "pack_blend.py")
& $Blender -b $blend --python (Join-Path $scripts "export_for_godot.py") -- $glb
Write-Host "[6/6] Godot import..."
& $Godot --headless --path (Join-Path $game "godot") --import
Write-Host "Done. Run the game: godot\run.bat  (or open godot\project.godot in Godot 4.8)"
