from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pathlib import Path
import engine

app = FastAPI(title="MemoryMesh 2.0")

@app.get("/")
def home():
    return FileResponse(Path(__file__).with_name("index.html"))

@app.get("/api/state")
def state():
    return engine.snapshot()

@app.post("/api/parse")
def parse(d: dict):
    try:
        return engine.parse(d["text"])
    except (ValueError, KeyError) as exc:
        raise HTTPException(400, str(exc))

@app.post("/api/memory")
def memory(d: dict):
    try:
        return engine.ingest(d)
    except (ValueError, KeyError, TypeError) as exc:
        raise HTTPException(400, str(exc))

@app.get("/api/query")
def query(q: str, context: str = "", as_of: str = ""):
    try:
        return engine.query(q, context, as_of)
    except ValueError as exc:
        raise HTTPException(400, str(exc))

@app.post("/api/demo")
def demo():
    return engine.demo()

@app.post("/api/reset")
def reset():
    engine.reset()
    return {"ok": True}

@app.get("/api/ai")
def ai_status():
    return engine.ai.status()

@app.post("/api/warmup")
def warmup():
    try:
        return {"scores": engine.ai.warmup(), "status": engine.ai.status()}
    except Exception as exc:
        raise HTTPException(503, "Model initialization failed: " + str(exc))
