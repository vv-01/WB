from sentence_transformers import SentenceTransformer
import numpy as np
import os

from dotenv import load_dotenv

# Load env file if exists
load_dotenv()
USE_GPU = os.getenv("USE_GPU", "0") == "1"
device = "cuda" if USE_GPU else "cpu"
print(f"[Embeddings] Device set to use {device.upper()}")

# Use a small/speedy model for PoC
MODEL_NAME = os.getenv("SBERT_MODEL", "all-MiniLM-L6-v2")
_use_gpu = os.getenv("USE_GPU", "1") == "1"

model = SentenceTransformer(MODEL_NAME)


def embed_text(text: str):
    """
    Return embedding as list[float].
    """
    vec = model.encode(text, normalize_embeddings=True)
    # convert numpy to native list for JSON/DB storage
    return vec.tolist()


def cosine_similarity(vec1, vec2):
    v1 = np.array(vec1)
    v2 = np.array(vec2)
    denom = (np.linalg.norm(v1) * np.linalg.norm(v2))
    if denom == 0:
        return 0.0
    return float(np.dot(v1, v2) / denom)
