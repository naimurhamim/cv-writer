@echo off
REM Developer-style launcher (no auto browser open).
REM Author: MD Naimur Rashid
cd /d "%~dp0"

REM Pick the first available Python: py launcher with -3.10, then plain python.
where py >nul 2>nul
if not errorlevel 1 (
    py -3.10 "%~dp0app.py"
    goto :end
)
where python >nul 2>nul
if not errorlevel 1 (
    python "%~dp0app.py"
    goto :end
)

echo Python is not on PATH.
echo Install Python 3.10 from https://www.python.org/downloads/
pause
exit /b 1

:end
pause
