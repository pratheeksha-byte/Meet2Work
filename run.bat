@echo off
cd /d "%~dp0"
if not exist .venv python -m venv .venv || goto fail
call .venv\Scripts\activate.bat
python -m pip install -r requirements.txt || goto fail
if not exist .env (
  copy .env.example .env
  echo Fill in .env, save it, close Notepad.
  notepad .env
)
start "" cmd /c "timeout /t 8 >nul & start http://127.0.0.1:8000"
python -m uvicorn server:app --host 127.0.0.1 --port 8000
:fail
pause
