@echo off
cd /d "%~dp0"
python collect.py --download
set COLLECT_STATUS=%ERRORLEVEL%
python port_data.py
if errorlevel 1 exit /b 1
if not "%COLLECT_STATUS%"=="0" echo One or more sources failed. See output\run_report.json.
exit /b %COLLECT_STATUS%
