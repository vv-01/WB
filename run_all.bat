@echo off
setlocal

REM =============================
REM Wellbeing API - Full Setup + Run
REM =============================

echo [1/6] Creating virtual environment...
if not exist ".venv" (
    python -m venv .venv
)

echo [2/6] Activating virtual environment...
call .venv\Scripts\activate.bat

echo [3/6] Installing dependencies...
pip install --upgrade pip >nul
pip install -r requirements.txt

echo [4/6] Checking Ollama installation...
where ollama >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo ❌ Ollama not found! Please install Ollama from https://ollama.com/download
    pause
    exit /b 1
)

echo [5/6] Ensuring Ollama model 'mistral' is available...
ollama list | findstr /C:"mistral" >nul
if %ERRORLEVEL% NEQ 0 (
    echo Pulling mistral model...
    ollama pull mistral
) else (
    echo ✅ Mistral model already available
)

echo [6/6] Seeding database with test user...
python seed.py

echo 🚀 Starting FastAPI server at http://127.0.0.1:8000
uvicorn app.main:app --reload

endlocal
