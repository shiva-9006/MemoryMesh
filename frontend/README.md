# Vercel browser demo

The production Vercel deployment of MemoryMesh now runs the **free browser-local demo** from \`frontend/index.html\`, without a hosted Python backend. All supported operations run in JavaScript inside the browser.

## What works
- Store, modify, replace, merge, coexist, reject, or flag memories by explicit rule.
- Temporal history, operational context filtering, source evidence and confidence labels.
- Interactive graph, decision audit trail, lexical retrieval and synthetic demo scenario.
- Browser-local data persistence via \`localStorage\` across refreshes on the same browser.

## Important limitations
- No pretrained MiniLM, DeBERTa, or FAISS models run in this deployment.
- Rule-based conflict detection is not equivalent to natural language inference.
- Memories are **not** synced between devices, users, or browsers. Clearing site data deletes them.
- This is a demo, not a server-side long-term memory service.
- There is no authentication; use only synthetic public examples.

The original Python FastAPI and AI code remains in the repository for local execution or future dedicated hosting.

## Deployment
- Connected Vercel project's root directory: \`frontend\`
- Framework preset: Other
- No Vercel environment variables or external backend required for the browser demo.
- Push to \`main\` for automatic Vercel deployment.

To run locally, serve \`frontend/\` using a static web server.
