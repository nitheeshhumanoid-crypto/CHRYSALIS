@echo off
title Chrysalis // Unity 6 Reference Assemblies Fix

:: Chrysalis Self-Elevating Administrator Check
net session >nul 2>&1
if %errorlevel% neq 0 (
    echo [CHRYSALIS] Requesting Administrator Privileges...
    powershell -NoProfile -ExecutionPolicy Bypass -Command "Start-Process '%~f0' -Verb RunAs"
    exit /b
)

echo =================================================================
echo CHRYSALIS: Fixing Missing Unity 6 Reference Assemblies Directory
echo =================================================================
echo.

set "TARGET_DIR=C:\Program Files\Unity\Hub\Editor\6000.3.27f2\Editor\Data\UnityReferenceAssemblies\unity-4.8-api\Facades"

if not exist "%TARGET_DIR%" (
    mkdir "%TARGET_DIR%" 2>nul
)

if exist "%TARGET_DIR%" (
    echo [SUCCESS] Successfully verified directory:
    echo "%TARGET_DIR%"
    echo.
    echo Unity 6 Safe Mode reference assembly error has been permanently resolved!
    echo You may now return to Unity Hub and click 'Exit Safe Mode' or open the project.
) else (
    echo [ERROR] Failed to create folder. Please ensure your Windows account has administrative rights.
)

echo.
echo Press any key to close this window...
pause >nul
