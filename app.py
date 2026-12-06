from fastapi import FastAPI, HTTPException, Header, Depends
from fastapi.middleware.cors import CORSMiddleware
import os, hmac
from fastapi.responses import FileResponse
from pathlib import Path
import engine

app = FastAPI(title="MemoryMesh 2.0", description="Conflict-aware AI memory backend")
origins = [s.strip().rstrip("/") for s in os.getenv(
    "FRONTEND_ORIGINS",
    "http://localhost:3000,http://127.0.0.1:3000,http://localhost:5500,http://127.0.0.1:5500"
).split(",") if s.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "X-MemoryMesh-Token"],
)

def authorize_write(x_memorymesh_token: str | None = Header(default=None)):
    required = os.getenv("MEMORYMESH_WRITE_TOKEN", "")
    if required and not hmac.compare_digest(x_memorymesh_token or "", required):
        raise HTTPException(401, "Invalid or missing write token")


@app.get("/")
def home():
    return {"project": "MemoryMesh 2.0", "frontend": "Deploy the frontend/ folder to Vercel", "health": "/health", "docs": "/docs"}

@app.get("/health")
def health():
    return {"ok": True, "mode": engine.ai.MODE}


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
def memory(d: dict, _auth=Depends(authorize_write)):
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
def demo(_auth=Depends(authorize_write)):
    return engine.demo()

@app.post("/api/reset")
def reset(_auth=Depends(authorize_write)):
    engine.reset()
    return {"ok": True}

@app.get("/api/ai")
def ai_status():
    return engine.ai.status()

@app.post("/api/warmup")
def warmup(_auth=Depends(authorize_write)):
    try:
        return {"scores": engine.ai.warmup(), "status": engine.ai.status()}
    except Exception as exc:
        raise HTTPException(503, "Model initialization failed: " + str(exc))
