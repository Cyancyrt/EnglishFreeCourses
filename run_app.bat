@echo off
cd /d "%~dp0"
if not exist output\content.sqlite (
  echo Run install_app.bat first to restore the data and audio.
  pause
  exit /b 1
)
if exist .venv\Scripts\python.exe (
  .venv\Scripts\python.exe run_app.py --preview
) else (
  python run_app.py --preview
)
pause
