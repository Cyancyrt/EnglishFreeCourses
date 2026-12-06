@echo off
cd /d "%~dp0"
python port_data.py || exit /b 1
python export_app.py --preview || exit /b 1
python export_app.py || exit /b 1
python -m unittest discover -s tests -v || exit /b 1
python governance.py summary
