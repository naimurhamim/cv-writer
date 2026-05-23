@echo off
title CV Updater
REM CV Updater - friendly launcher: auto-opens browser, picks a free port.
REM Author: MD Naimur Rashid
cd /d "%~dp0"

echo.
echo  =========================================================
echo    CV Updater  -  by MD Naimur Rashid
echo  =========================================================
echo.

REM Prefer the Python launcher (py -3.10), fall back to plain python.
where py >nul 2>nul
if not errorlevel 1 (
    py -3.10 "%~dp0launcher.py"
    goto :end
)
where python >nul 2>nul
if not errorlevel 1 (
    python "%~dp0launcher.py"
    goto :end
)

echo Python is not on PATH.
echo Install Python 3.10 from https://www.python.org/downloads/
echo and run:   pip install -r requirements.txt
pause
exit /b 1

:end
echo.
echo CV Updater closed. You can close this window.
pause >nul
