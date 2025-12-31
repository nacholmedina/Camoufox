@echo off
REM Camoufox Priority Setup - Windows
REM Installs Camoufox and its dependencies

echo ================================================
echo CAMOUFOX SETUP FOR RAINCATCHER TESTING
echo ================================================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found!
    echo Please install Python from https://www.python.org/
    pause
    exit /b 1
)

echo [1/4] Upgrading pip...
python -m pip install --upgrade pip

echo.
echo [2/4] Installing Camoufox with stealth features...
python -m pip install camoufox[stealth] --upgrade

echo.
echo [3/4] Installing browserforge (Camoufox dependency)...
python -m pip install browserforge --upgrade

echo.
echo [4/4] Installing Playwright as fallback...
python -m pip install playwright
python -m playwright install chromium

echo.
echo ================================================
echo INSTALLATION COMPLETE!
echo ================================================
echo.
echo To run the test:
echo   python camoufox_priority_tester.py
echo.
echo The script will:
echo 1. Try Camoufox first (best anti-detection)
echo 2. Fall back to Playwright if Camoufox fails
echo.
echo Remember to set your password in the script!
echo ================================================
pause
