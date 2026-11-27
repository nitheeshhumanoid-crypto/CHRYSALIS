@echo off
title Chrysalis // Standalone Native Executable
cd /d "D:\Chrysalis"

echo ==========================================================================
echo Launching Chrysalis Maternal-Fetal PK Standalone Executable (.exe)...
echo ==========================================================================

if exist "D:\Chrysalis\ChrysalisTwin\ChrysalisTwin.exe" (
    start "" "D:\Chrysalis\ChrysalisTwin\ChrysalisTwin.exe"
    exit
)

if exist "D:\Chrysalis\ChrysalisTwin.exe" (
    start "" "D:\Chrysalis\ChrysalisTwin.exe"
    exit
)

echo [ERROR] ChrysalisTwin.exe was not found.
pause
