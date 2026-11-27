@echo off
title Chrysalis // Maternal-Fetal Pharmacokinetic Digital Twin
cd /d "D:\Chrysalis"

echo ==========================================================================
echo Launching Chrysalis Maternal-Fetal PK Digital Twin Desktop (Live Engine)...
echo ==========================================================================

REM Launch live Python engine & WebGL GUI directly for instant updates
if exist "C:\Users\acer\AppData\Local\Python\pythoncore-3.14-64\python.exe" (
    start "" "C:\Users\acer\AppData\Local\Python\pythoncore-3.14-64\python.exe" ChrysalisApp.py
    exit
)

REM Fallback to standalone executable if system python is used
if exist "D:\Chrysalis\dist\ChrysalisTwin\ChrysalisTwin.exe" (
    start "" "D:\Chrysalis\dist\ChrysalisTwin\ChrysalisTwin.exe"
    exit
)

if exist "D:\Chrysalis\ChrysalisTwin\ChrysalisTwin.exe" (
    start "" "D:\Chrysalis\ChrysalisTwin\ChrysalisTwin.exe"
    exit
)

python ChrysalisApp.py
exit
