@echo off
cd /d "%~dp0"
echo Starting AiYX Backend Service...
echo.
python -m ayx_growth_intel.api.main
pause
