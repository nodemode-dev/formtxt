@echo off
setlocal
cd /d "%~dp0.."
call setup\build_frontend.bat || exit /b 1
call setup\freeze_backend.bat || exit /b 1
if not exist src-tauri\icons\icon.ico call frontend\node_modules\.bin\tauri.cmd icon assets\formtxt_icon.png -o src-tauri\icons
call frontend\node_modules\.bin\tauri.cmd build %* && goto :built
echo [formtxt] the Tauri build stopped; trying once more in 15 seconds, since a tool Tauri downloads for the installers can arrive damaged ^(hash mismatch^) and the Rust side is already built
ping -n 16 127.0.0.1 >nul
call frontend\node_modules\.bin\tauri.cmd build %* || exit /b 1
:built
echo [formtxt] bundles are in src-tauri\target\release\bundle
