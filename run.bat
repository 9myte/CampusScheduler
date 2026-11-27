@echo off
title Campus Event Scheduler
cls
echo ======================================================================
echo    CAMPUS EVENT SCHEDULER AND CONFLICT DETECTOR
echo ======================================================================
echo  Starting local Python server and opening desktop dashboard...
echo  (Press Ctrl+C to stop the server when done)
echo ======================================================================
echo.

python main.py

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [ERROR] Python could not be launched.
    echo Please ensure Python 3 is installed and added to your PATH environment variable.
    echo You can also open 'index.html' directly in your browser.
    echo.
    pause
)
