@echo off
REM Build a standalone Windows .exe of CV Updater using PyInstaller.
REM Uses a clean local virtual environment so unrelated packages
REM (TensorFlow, PyTorch, OpenCV, etc.) don't get bundled.
REM Author: MD Naimur Rashid

cd /d "%~dp0"
setlocal

REM Find Python: prefer py launcher, fall back to plain python.
set "PY="
where py >nul 2>nul
if not errorlevel 1 set "PY=py -3.10"
if "%PY%"=="" (
    where python >nul 2>nul
    if not errorlevel 1 set "PY=python"
)
if "%PY%"=="" (
    echo Python is not on PATH.
    echo Install Python 3.10 from https://www.python.org/downloads/
    pause & exit /b 1
)

set "VENV=%~dp0build-venv"

echo.
echo  =========================================================
echo    Building CV Updater.exe  (this takes 1-2 minutes)
echo  =========================================================
echo.

if not exist "%VENV%\Scripts\python.exe" (
    echo Creating clean virtual environment in build-venv\ ...
    %PY% -m venv "%VENV%"
    if errorlevel 1 (
        echo Failed to create virtual environment.
        pause & exit /b 1
    )
)

set "VPY=%VENV%\Scripts\python.exe"

echo Installing the packages CV Writer needs ...
"%VPY%" -m pip install --quiet --upgrade pip
"%VPY%" -m pip install --quiet Flask python-docx docx2pdf pywin32 pyinstaller
if errorlevel 1 (
    echo Failed to install packages.
    pause & exit /b 1
)

REM Wipe previous build outputs
if exist "build"           rmdir /s /q "build"
if exist "dist"            rmdir /s /q "dist"
if exist "CV Updater.spec" del   /q "CV Updater.spec"

echo.
echo Compiling ...
"%VPY%" -m PyInstaller ^
    --noconfirm ^
    --clean ^
    --name "CV Updater" ^
    --onefile ^
    --console ^
    --add-data "templates;templates" ^
    --add-data "static;static" ^
    --add-data "CV_Naimur_Rashid.docx;." ^
    --collect-submodules docx ^
    --collect-submodules docx2pdf ^
    --hidden-import pythoncom ^
    --hidden-import win32com ^
    --hidden-import win32com.client ^
    launcher.py

if errorlevel 1 (
    echo.
    echo ====== Build FAILED. See messages above. ======
    pause & exit /b 1
)

echo.
echo =========================================================
echo    Build complete!
echo    Output:   %~dp0dist\CV Updater.exe
echo =========================================================
echo.
echo Copy "CV Updater.exe" anywhere - it will create
echo  'data' and 'output' folders next to itself on first run.
echo.
pause
endlocal
