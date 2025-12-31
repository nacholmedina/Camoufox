@echo off
REM Quick fix for Camoufox GeoIP dependency

echo Installing Camoufox GeoIP extra...
python -m pip install "camoufox[geoip]"

echo.
echo Installation complete!
echo You can now run: python camoufox_working.py
pause
