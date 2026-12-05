# MemoryMesh — Spectov prototype

Local, persistent conflict-aware memory application. Python 3.10+.

## Run on Windows
Open a terminal in this folder:
```
py -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m uvicorn app:app --host 127.0.0.1 --port 8000
```
Open http://127.0.0.1:8000. API documentation: /docs. On Linux/macOS use python3 and .venv/bin/python.

## Demo
Click Load demo once on an empty database. Query Server A Python version in production as of 2026-02-01 (3.10), then 2026-06-15 (3.12 with conflict warning). Query testing as of 2026-06-15 (3.11). Inspect graph, evidence and audit. Add a low-trust claim to demonstrate rejection. Reset deletes local data after confirmation.

## Architecture
Browser -> FastAPI -> structured extraction -> entity/attribute/context matching -> temporal interval and trust rules -> SQLite -> graph, audit, context/date-filtered retrieval. Dependencies are explicit IDs and inactive dependencies generate warnings. Effective intervals are start-inclusive/end-exclusive. Source trust is user-supplied, not calibrated probability. Contradictions are incompatible values for a single-valued attribute within the same context and time. Explicit trusted updates close old intervals. Correction/refinement uses the same interval mechanism. Historical records remain available. No API key or model downloads needed. Retrieval uses lexical matching; extraction supports a restricted sentence grammar, not general NLP. No LLM, embeddings, NLI, authentication, or production concurrency guarantees. Source reliability is not independently verified. Intended for a local hackathon demonstration, not arbitrary factual inference.

## Tests
Install pytest separately and run `python -m pytest -q`. Tests use temporary databases.
