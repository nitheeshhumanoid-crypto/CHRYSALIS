@echo off
title Launch Chrysalis Unity Project (WebGL Ready)
echo ==============================================================================
echo Launching Chrysalis Unity Project with WebGL Settings...
echo ==============================================================================
echo Project Path: D:\Chrysalis\ChrysalisUnity
echo Unity Editor: C:\Program Files\Unity\Hub\Editor\6000.3.27f2\Editor\Unity.exe
echo.
start "" "C:\Program Files\Unity\Hub\Editor\6000.3.27f2\Editor\Unity.exe" -projectPath "D:\Chrysalis\ChrysalisUnity"
echo Unity Editor launched. The ChrysalisWebGLSetup script will automatically:
echo  1. Configure WebGL Player Settings (Disabled Compression, Run in Background)
echo  2. Verify or generate the Preventive Screening Scene
echo.
pause
