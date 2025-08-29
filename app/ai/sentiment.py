from transformers import pipeline
import os

from dotenv import load_dotenv

# Load env file if exists
load_dotenv()
USE_GPU = os.getenv("USE_GPU", "0") == "1"
device = 0 if USE_GPU else -1
print(f"[Sentiment] Device set to use {'GPU' if USE_GPU else 'CPU'}")

# Simple sentiment classifier. For PoC we use default HF model.
# If you want a more nuanced emotion model, replace MODEL with a GoEmotions checkpoint.
MODEL = os.getenv("SENTIMENT_MODEL", "distilbert-base-uncased-finetuned-sst-2-english")
USE_GPU = os.getenv("USE_GPU", "0") == "1"

# device = 0 for GPU, -1 for CPU
device = 0 if USE_GPU else -1
classifier = pipeline("sentiment-analysis", model=MODEL, device=device)


def analyze(text: str):
    """
    Return (label, score). Truncates long text for speed.
    """
    # truncate to reasonable length for faster inference
    snippet = text[:1000]
    out = classifier(snippet)
    if isinstance(out, list) and len(out) > 0:
        label = out[0].get("label")
        score = float(out[0].get("score", 0.0))
        return label, score
    return None, None

def analyze_sentiment(text: str):
    """
    Return dict with label + score.
    """
    snippet = text[:1000]
    out = classifier(snippet)
    if isinstance(out, list) and len(out) > 0:
        return {
            "label": out[0].get("label"),
            "score": float(out[0].get("score", 0.0))
        }
    return {"label": None, "score": None}