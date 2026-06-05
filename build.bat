@echo off
title VEIN Mod Loader - Build

echo.
echo  VEIN Mod Loader v2.0.0 - Build Script
echo  =======================================
echo.

:: Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo  [ERROR] Python not found. Install Python 3.7+ and add it to PATH.
    pause
    exit /b 1
)

:: Check PyInstaller
python -m PyInstaller --version >nul 2>&1
if errorlevel 1 (
    echo  [!] PyInstaller not found. Installing...
    pip install pyinstaller
    if errorlevel 1 (
        echo  [ERROR] Failed to install PyInstaller.
        pause
        exit /b 1
    )
)

:: Clean old build artifacts
echo  [*] Cleaning previous build...
if exist build rmdir /s /q build
if exist dist  rmdir /s /q dist

:: Run build
echo  [*] Building executable...
echo.
python -m PyInstaller vein_app.spec

if errorlevel 1 (
    echo.
    echo  [ERROR] Build failed. Check output above for details.
    pause
    exit /b 1
)

:: Verify output exists
if not exist "dist\Vein_Mod_Loader.exe" (
    echo.
    echo  [ERROR] Build reported success but executable not found.
    pause
    exit /b 1
)

echo.
echo  [OK] Build complete.
echo  Output: dist\Vein_Mod_Loader.exe
echo.

explorer dist

pause
