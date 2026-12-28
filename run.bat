@echo off
chcp 65001 >nul
cd /d "%~dp0"
if not exist .venv (
  echo Installing for the first time...
  python -m venv .venv
  .venv\Scripts\pip install -r requirements.txt
)
start "" http://127.0.0.1:5000
.venv\Scripts\python app.py
