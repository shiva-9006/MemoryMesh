"""Lazy CPU inference; AI mode raises errors rather than silently falling back."""
import os
import threading
from functools import lru_cache

MODE = os.getenv("MEMORY_MODE", "ai")
EMBED = "sentence-transformers/all-MiniLM-L6-v2"
NLI = "cross-encoder/nli-deberta-v3-small"
lock = threading.RLock()

@lru_cache(maxsize=1)
def encoder():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(EMBED, device="cpu")

@lru_cache(maxsize=1)
def classifier():
    from transformers import pipeline
    return pipeline("text-classification", model=NLI, device=-1)

def rank(q, texts):
    if not texts:
        return []
    import faiss
    import numpy as np
    with lock:
        x = np.asarray(encoder().encode(texts, normalize_embeddings=True), dtype="float32")
        v = np.asarray(encoder().encode([q], normalize_embeddings=True), dtype="float32")
        index = faiss.IndexFlatIP(x.shape[1])
        index.add(x)
        scores, ids = index.search(v, len(texts))
    return [(int(i), float(s)) for i, s in zip(ids[0], scores[0])]

def compare(a, b):
    with lock:
        result = classifier()({"text": a, "text_pair": b}, top_k=None)
    if result and isinstance(result[0], list):
        result = result[0]
    return {entry["label"].lower(): float(entry["score"]) for entry in result}

def status():
    if MODE != "ai":
        return {
            "mode": MODE,
            "embedding": None,
            "nli": None,
            "loaded": False,
            "reason": "Free hosting: deterministic rules and lexical retrieval; pretrained models disabled",
        }
    return {"mode": MODE, "embedding": EMBED, "nli": NLI,
            "loaded": bool(encoder.cache_info().currsize and classifier.cache_info().currsize)}

def warmup():
    if MODE != "ai":
        return {"mode": MODE, "message": "Lightweight mode ready; no pretrained models loaded"}
    encoder()
    classifier()
    rank("test", ["test"])
    return compare("The server is online.", "The server is offline.")

if __name__ == "__main__":
    print(warmup())
