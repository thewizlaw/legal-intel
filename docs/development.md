# Local Development and Operations

## Environment variables

Create `.env` in the repository root:

```dotenv
DATABASE_URL=postgresql+psycopg2://USER:PASSWORD@localhost:5432/legal_intel
OPENROUTER_API_KEY=your_openrouter_api_key
```

`backend/app/config/database.py` resolves the repository root and loads that `.env`. The LLM service modules also call `load_dotenv()`. Keep secrets out of Git and avoid sharing real values in logs or screenshots.

## Backend installation

From the repository root:

```bash
python -m venv .venv
source .venv/bin/activate       # macOS/Linux
python -m pip install --upgrade pip
python -m pip install -r backend/requirements.txt
python -m pip install pymupdf   # needed for extract.py; currently omitted from requirements.txt
```

Prepare PostgreSQL/pgvector and follow the extraction/import/embedding instructions in [data-pipeline.md](data-pipeline.md).

Start the API:

```bash
uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
```

## Frontend installation

In another terminal:

```bash
cd frontend
npm install
npm run dev
```

Available scripts from `frontend/package.json`:

```bash
npm run dev
npm run build
npm run lint
npm run preview
```

The current client uses `http://127.0.0.1:8000` directly. For multiple environments, move this value into a Vite environment variable (for example, `VITE_API_BASE_URL`) and centralize all API calls through the API service.

## CORS

The FastAPI app currently allows these development origins:

- `http://localhost:5173`
- `http://127.0.0.1:5173`

Use an explicit deployment allowlist in production. Do not combine broad wildcard origins with credentials.

## Model runtime

The search service lazily loads and caches BGE-M3 and BGE reranker model objects. Both are configured for CPU execution, and PyTorch CPU threads are set to two. Initial requests may incur model-load latency. Model weights require local storage and sufficient memory.

## Troubleshooting checklist

| Symptom | Checks |
|---|---|
| API fails during startup with missing `DATABASE_URL` | Confirm `.env` is at the repository root and variable name/value are correct. |
| PostgreSQL connection fails | Confirm the server is running, database exists, credentials are valid, and driver URL matches installed driver. |
| pgvector type/extension error | Install pgvector for the PostgreSQL instance and run `CREATE EXTENSION IF NOT EXISTS vector;`. |
| Search returns no sections | Confirm BNS rows imported and embeddings are non-null; inspect source extraction and filters. |
| OpenRouter call fails | Check `OPENROUTER_API_KEY`, network access, provider availability, and configured model alias. |
| Browser cannot reach API | Confirm API port, frontend base URL, and FastAPI CORS origins. |
| First search is slow | Model downloads/initialization may be occurring; inspect process memory and logs. |
| `extract.py` cannot import `pymupdf` | Install PyMuPDF; it was missing from backend requirements at inspection. |

## Production hardening checklist

- Pin/lock Python dependencies and record supported Python/Node versions.
- Configure environment-specific API URLs and CORS.
- Add authentication/authorization if case data is stored or access is restricted.
- Add rate limits, request limits, timeouts, retry/backoff policies, and graceful model-provider error handling.
- Avoid logging raw case narratives or secrets.
- Add structured logs, health/readiness checks, metrics, and database migration management.
- Test backup/restore and embedding re-indexing procedures.
- Track model identifier/version and source Act version alongside evaluation results.
