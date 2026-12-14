@echo off
setlocal
title Green Vein - OSC
where py.exe >nul 2>nul
if errorlevel 1 (
    python.exe "%~dp0controller.py"
) else (
    py.exe -3 "%~dp0controller.py"
)
if errorlevel 1 (
    echo Please install Python 3 with Tcl/Tk support and run this file again.
    pause
)
