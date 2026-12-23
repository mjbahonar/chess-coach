@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  echo First run: setting up...
  py -3 -m venv .venv || python -m venv .venv
)
.venv\Scripts\python -c "import chess" 2>nul || .venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python app.py %*
if errorlevel 1 pause
