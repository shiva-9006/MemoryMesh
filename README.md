# MemoryMesh 2.0 — Spectov Hackathon

**Conflict-aware long-term AI memory** using Python, FastAPI, SQLite, NetworkX, Sentence Transformers, FAISS and DeBERTa NLI.

## Capabilities
- Store dated, contextual facts with provenance and confidence estimates.
- Identify potential contradictions; preserve previous valid time intervals.
- Keep distinct contexts and rejected evidence visible in an audit trail.
- Retrieve context-appropriate facts by semantic similarity.
- View memory nodes, evidence sources, conflicts and dependencies in a browser dashboard.
- Built-in synthetic conflict demonstration.

## Installation on Windows
Python **3.11** is recommended (Python 3.13 has not been verified with all AI dependencies).
```powershell
py -3.11 -m venv .venv
.venv\Scripts\python -m pip install --upgrade pip
.venv\Scripts\python -m pip install torch --index-url https://download.pytorch.org/whl/cpu
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python ai.py
.venv\Scripts\python -m uvicorn app:app --host 127.0.0.1 --port 8000
```
Open http://127.0.0.1:8000; API documentation: http://127.0.0.1:8000/docs.

First run downloads pretrained model weights and requires an Internet connection. CPU execution is supported but uses substantial memory.

## Architecture
`Browser → FastAPI → structured fact extraction → MiniLM / FAISS retrieval → DeBERTa NLI comparison → temporal, source and context decision → SQLite → graph + semantic retrieval`.

AI is enabled by default (`MEMORY_MODE=ai`). No silent model-to-rules fallback is used. If the model libraries are unavailable, model initialization fails explicitly.

## Demonstration
1. Click **Initialize AI models**, then **Load demo** on an empty database.
2. Query *Which Python version does Server A use?* with context **production** as of **2026-02-01** (3.10).
3. Repeat with **2026-06-15** (3.12 with an unverified conflict).
4. Switch context to **testing** (3.11).
5. Show graph, evidence provenance and decision history.

## Tests
```powershell
$env:MEMORY_MODE='baseline'
.venv\Scripts\python -m pytest -q
Remove-Item Env:MEMORY_MODE
```
The baseline tests pass locally with a mock integration. **Actual pretrained model inference and browser UI were not validated in this environment.** Run `python ai.py` on your machine before recording your final hackathon submission.

## Deployment
Build: `pip install -r requirements.txt`
Start: `uvicorn app:app --host 0.0.0.0 --port $PORT`

Use a host with enough RAM for CPU inference. Set `MEMORY_DB` to a persistent volume path if data should survive restarts. There is no authentication; **only use synthetic demo data in public deployments**.

## Current limitations
- Fact extraction is pattern-based and accepts structured fields for other inputs.
- Contradiction scoring uses pretrained NLI, but actual decisions remain conservative and rule-guided.
- Source reliability is user-provided rather than calibrated, and numeric revisions are treated cautiously.
- FAISS indexes are built on demand (for a modest memory set); no persistent ANN service.
- No generative LLM is required: responses are templates grounded in stored evidence.

## Submission
Add your actual demo video URL and measured results here after running the AI models successfully.
