@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  python -m venv .venv || goto fail
)
.venv\Scripts\python.exe -m pip install -r requirements.txt || goto fail
.venv\Scripts\python.exe -m pip check || goto fail
.venv\Scripts\python.exe setup_website.py %* || goto fail
echo Installation completed. Run run_app.bat.
pause
exit /b 0
:fail
echo Installation failed. Read the error above and README.md. Retry in the same folder; completed stages are retained.
pause
exit /b 1
