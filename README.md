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


## Split deployment: Vercel frontend + Render AI backend

The repository now has two deployment targets:

```text
frontend/index.html      Static Vercel dashboard
frontend/api/config.js   Small Vercel function exposing only the public backend URL
frontend/vercel.json     Vercel configuration
app.py, engine.py, ai.py  FastAPI server and pretrained AI engine on Render
render.yaml              Render Python service + persistent SQLite disk
```

### 1. Deploy backend on Render

Go to https://dashboard.render.com/blueprints and import this GitHub repository.
The `render.yaml` blueprint provisions **a paid Render standard web service and persistent disk**.
Review pricing before approving. A sufficiently sized paid instance is important for Torch and
the MiniLM and DeBERTa weights. Model inference is CPU-only and first requests may be slow.

When prompted, set:
- `FRONTEND_ORIGINS` = your Vercel URL, e.g. `https://memorymesh-frontend.vercel.app` (comma-separate exact origins if more than one).
- `MEMORYMESH_WRITE_TOKEN` = a long, randomly generated token you will enter into the frontend at demo time.

Render provisions `MEMORY_DB=/var/data/memory.db` and a persistent disk at `/var/data`.
This ensures SQLite survives deployments and instance restarts. Do not use the free plan for
persistent production memory: free filesystems are ephemeral, and free memory may not fit the
models. Once Render is live, note your actual backend `https://...onrender.com` URL.
Confirm `GET /health`, `GET /docs` and `GET /api/ai` work.

If you already deployed the backend manually, you can instead configure it yourself:
set build `pip install -r requirements.txt`,
start `uvicorn app:app --host 0.0.0.0 --port $PORT`,
plus `MEMORY_MODE=ai`, `FRONTEND_ORIGINS`, and `MEMORYMESH_WRITE_TOKEN`.
Attach a persistent disk and set `MEMORY_DB` to the database path on it.

### 2. Deploy frontend on Vercel

Open https://vercel.com/new and import this same repository a second time.
**Set Root Directory to `frontend`**, Framework Preset to **Other**, and leave
the build command empty. This deploys plain HTML and the tiny `api/config.js` Node function.
Set a Vercel environment variable **`MEMORYMESH_API_URL`** to your actual **HTTPS**
Render backend URL (no `/api` suffix). Redeploy after changing the variable.

Go to `https://YOUR-VERCEL-DOMAIN/`, verify the backend status, and paste
the `MEMORYMESH_WRITE_TOKEN` into the password field to enable write/demo/reset requests.

### 3. CORS and cross-origin connectivity

The backend allows only origins listed in `FRONTEND_ORIGINS`. If you use Vercel
Preview URLs, add their **exact origins** to this value (comma-separated) and
redeploy Render. CORS is not authentication; the optional token protects write endpoints.
Queries and memory graph data remain publicly readable, so **only upload synthetic facts**.

### 4. Local development

For local backend on port 8000 run `python -m uvicorn app:app --reload`.
For the Vercel frontend you can run `vercel dev` from `frontend/` after installing
the Vercel CLI and configuring `MEMORYMESH_API_URL`. The frontend's
`/api/config` requires Vercel's dev server (opening the HTML directly won't supply it).

### Limitations and costs
- Render Blueprint **plan: standard** and disk cost money; review prices in Render.
- First model downloads and CPU inference may be slow. This is not yet load-tested.
- SQLite on a disk is single-instance and is not multi-region replicated.
- The API permits public read access; token-gated writes are suitable only for a controlled synthetic demo.
- A deployed frontend is not a proof that pretrained AI inference works: test the full demo before submitting.


## Render free demo (deployed by render.yaml)

**The active Render Blueprint is now FREE ONLY.** It uses `requirements-free.txt`
and `MEMORY_MODE=baseline`; this disables pretrained MiniLM, DeBERTa and FAISS.
The full pretrained-model code remains in `ai.py` and can still run on a
sufficiently provisioned machine with `requirements.txt` and `MEMORY_MODE=ai`.

On Render free hosting:
- **Available:** fact ingestion, temporal version history, rule-based conflict handling,
  context filters, provenance, memory graph, lexical keyword retrieval.
- **Unavailable:** pretrained semantic embeddings, DeBERTa entailment/contradiction
  scoring, and FAISS vector nearest-neighbor search.
- **Ephemeral:** SQLite is stored at `/tmp/memorymesh-demo.db` and may reset on
  restarts, deployments or spin-down. Not suitable for real long-term memory.
- **Free service limitations:** limited RAM/CPU, cold starts after inactivity, possible
  resource quotas and service suspension under Render's free policy.
- **Safety:** write endpoints require `MEMORYMESH_WRITE_TOKEN` generated by Render.
  Read endpoints remain public. Use synthetic demo data only.

To deploy: create or approve a Render Blueprint from `render.yaml`. No paid disk
or plan is requested. In Render's service Environment tab, copy the
`MEMORYMESH_WRITE_TOKEN` into the deployed frontend's token field.
Don't commit the token or put it in Vercel's `MEMORYMESH_API_URL`.

Set the Vercel frontend environment variable `MEMORYMESH_API_URL` to the Render
backend's HTTPS origin, then redeploy Vercel. The backend's CORS origin list contains
the production Vercel aliases used in this project.


## Current public Vercel demo

The no-cost Vercel site uses a standalone **browser-local demo**, not the Python backend. See [frontend/README.md](frontend/README.md) for honest feature boundaries. All original server-side AI code is preserved for separate local deployment. Do not claim the hosted site uses pretrained NLI/FAISS.
