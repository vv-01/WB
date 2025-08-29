# Wellbeing PoC (FastAPI + SQLite + Ollama)

## Prerequisites

- Python 3.10+
- pip
- Ollama installed and model pulled (`ollama pull mistral`) — or ensure Ollama is reachable on PATH.
- (Optional) GPU + CUDA if you want faster HF inference.

## Setup

1. Create a virtual environment and activate it:
   ```bash
   python -m venv .venv
   # Windows (PowerShell)
   .\.venv\Scripts\Activate.ps1
   # Windows (cmd)
   .\.venv\Scripts\activate.bat
   ```

pip install -r requirements.txt

ollama pull mistral

python seed.py

uvicorn app.main:app --reload
