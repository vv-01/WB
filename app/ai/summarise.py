import subprocess
import shlex
import os

from dotenv import load_dotenv

# Load env file if exists
load_dotenv()
USE_GPU = os.getenv("USE_GPU", "0") == "1"
print(f"[Summarize] Ollama will run on {'GPU' if USE_GPU else 'CPU'} (if available)")

OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "mistral")
OLLAMA_TIMEOUT = int(os.getenv("OLLAMA_TIMEOUT", "25"))


def _run_ollama(prompt: str, timeout: int = OLLAMA_TIMEOUT):
    """
    Run ollama CLI. Returns stdout string. If Ollama is not available
    this will return an error message.
    """
    # Construct command: ollama run <model> "<prompt>"
    # Use shlex.split to handle spaces properly
    # Keep prompt as a single argument to Ollama (we wrap in quotes in list form)
    cmd = ["ollama", "run", OLLAMA_MODEL, prompt]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        if proc.returncode == 0:
            return proc.stdout.strip()
        else:
            return f"OLLAMA_ERR: {proc.stderr.strip() or proc.stdout.strip()}"
    except Exception as e:
        return f"ERROR: {e}"


def summarize_text(text: str) -> str:
    prompt = f"Summarize this journal in 3 concise bullet points:\n\n{text}\n\nBullets:"
    return _run_ollama(prompt)


def reframe_text(text: str) -> str:
    prompt = (
        "You are an empathetic coach. Reframe the following negative self-thought "
        "into a single, short, supportive inner-coach statement.\n\n"
        f"Text:\n{text}\n\nReframe:"
    )
    return _run_ollama(prompt)
