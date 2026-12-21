@echo off
cd /d D:\Docker\202607132101-aiyx-data-inteli-standalone\backend
echo Starting AiYX Backend Service...
echo.
python -m ayx_growth_intel.api.main
