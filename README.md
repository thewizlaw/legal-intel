# Legal Intel — Indian Legal Research Assistant

Legal Intel is a BNS-focused legal information application. It accepts a natural-language description of a situation, retrieves potentially relevant provisions of the **Bharatiya Nyaya Sanhita, 2023 (BNS)**, reranks the retrieved provisions, and uses an LLM to draft an informational explanation and (when useful) one follow-up question.

> **Important:** This is an informational research prototype, not legal advice. Retrieval and generated explanations may be incomplete or incorrect. Verify statutory text against authoritative, current sources and consult a qualified lawyer for advice.

## What the project currently implements

- PDF text extraction for the BNS document, including section segmentation and source-page tracking.
- JSON-based section import into PostgreSQL through SQLAlchemy.
- BGE-M3 section/query embeddings stored as 1,024-dimensional pgvector vectors.
- Semantic retrieval using cosine distance.
- Cross-encoder reranking using BGE Reranker v2 M3.
- OpenRouter-backed generation of a legal-information summary from retrieved BNS sections.
- OpenRouter-backed generation of one fact-focused follow-up question.
- A React/Vite interface for submitting a situation and viewing the answer, ranked provisions, and follow-up flow.
- A small labelled retrieval-evaluation dataset and script.

The inspected live retrieval/generation path is **BNS-only**. The repository also contains BNSS and BSA PDFs, but their presence does not mean those Acts are indexed or searchable by the current application.

## Architecture at a glance

```mermaid
flowchart TD
    U[User situation] --> FE[React + Vite]
    FE --> API[FastAPI GET /search/bns]
    API --> E[BGE-M3 query embedding]
    E --> DB[(PostgreSQL + pgvector)]
    DB --> V[Cosine-distance candidate retrieval]
    V --> R[BGE cross-encoder reranking]
    R --> C[Ranked BNS section context]
    C --> L[OpenRouter legal synthesis]
    C --> F[OpenRouter follow-up question]
    L --> OUT[JSON response]
    F --> OUT
    OUT --> FE
```

See [architecture documentation](docs/architecture.md) for component responsibilities and details.

## Technology stack

| Layer | Technology | Purpose |
|---|---|---|
| UI | React 19, Vite | Search experience and result rendering |
| API | FastAPI, Uvicorn | HTTP endpoints and orchestration |
| Database | PostgreSQL, SQLAlchemy | Persist statutory sections and metadata |
| Vector store | pgvector | Similarity search over section embeddings |
| Embeddings | Sentence Transformers, `BAAI/bge-m3` | Encode queries and statutory text |
| Reranker | Sentence Transformers CrossEncoder, `BAAI/bge-reranker-v2-m3` | Re-score retrieved query/section pairs |
| LLM access | OpenAI SDK through OpenRouter | Generate explanation and follow-up question |
| PDF parsing | PyMuPDF (`pymupdf`) | Extract text and page numbers from BNS PDF |

## Repository structure

```text
legal-intel/
├── backend/
│   ├── app/
│   │   ├── config/database.py          # SQLAlchemy engine and session factory
│   │   ├── routes/
│   │   │   ├── search_route.py         # Active vector/rerank/full search routes
│   │   │   └── bns_route.py             # BNS list/detail routes (not mounted currently)
│   │   ├── services/
│   │   │   ├── search_service.py       # Embedding, pgvector retrieval, reranking
│   │   │   ├── llm_service.py          # Legal-information generation
│   │   │   ├── question_service.py     # Follow-up generation and JSON parsing
│   │   │   └── bns_service.py          # BNS section database access
│   │   ├── main.py                     # FastAPI application and CORS setup
│   │   └── models.py                   # BNSSection SQLAlchemy model
│   ├── scripts/
│   │   ├── import_bns.py               # Load output JSON into PostgreSQL
│   │   ├── generate_bns_embeddings.py  # Generate and persist BGE-M3 vectors
│   │   ├── evaluate_retrieval.py       # Retrieval/reranker evaluation
│   │   └── evaluation_queries.json     # Hand-labelled evaluation cases
│   └── requirements.txt
├── data/
│   ├── BNS.pdf
│   ├── BNSS.pdf
│   └── BSA.pdf
├── frontend/
│   ├── src/pages/search_page.jsx       # Main active search page
│   ├── src/services/api.js             # Frontend API client
│   ├── src/components/                 # Includes some inactive scaffolding
│   └── package.json
├── output/bns_sections.json            # Extracted BNS sections
├── extract.py                          # BNS PDF-to-JSON extraction
└── docs/                                # Project documentation
```

## Quick start

### 1. Prerequisites

- Python and Node.js versions compatible with the dependencies in this repository.
- PostgreSQL with the pgvector extension installed.
- An OpenRouter API key.
- Enough local disk and memory for Sentence Transformers/PyTorch model downloads and inference.

### 2. Configure environment

Create a `.env` file in the **repository root**:

```dotenv
DATABASE_URL=postgresql+psycopg2://USER:PASSWORD@localhost:5432/legal_intel
OPENROUTER_API_KEY=your_openrouter_api_key
```

Do not commit this file or expose its values. Create the database, then enable pgvector:

```sql
CREATE EXTENSION IF NOT EXISTS vector;
```

### 3. Install backend dependencies

From the repository root:

```bash
python -m venv .venv
source .venv/bin/activate       # macOS/Linux
python -m pip install --upgrade pip
python -m pip install -r backend/requirements.txt
python -m pip install pymupdf   # required by extract.py; absent from requirements.txt at inspection
```

### 4. Extract, import, and embed BNS sections

Run from the repository root:

```bash
python extract.py
python -m backend.scripts.import_bns
python -m backend.scripts.generate_bns_embeddings
```

The import script asks for confirmation before deleting/replacing existing BNS records. Review its prompt carefully. See [data pipeline documentation](docs/data-pipeline.md).

### 5. Start the API

In the repository root, with the virtual environment active:

```bash
uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
```

Useful URLs:

- API health/root: `http://127.0.0.1:8000/`
- OpenAPI/Swagger UI: `http://127.0.0.1:8000/docs`

### 6. Start the frontend

In another terminal:

```bash
cd frontend
npm install
npm run dev
```

Vite normally serves the application at `http://localhost:5173`. The frontend currently calls `http://127.0.0.1:8000` directly; adjust this for another environment.

## Main API

The primary endpoint is `GET /search/bns`.

```bash
curl --get "http://127.0.0.1:8000/search/bns" \
  --data-urlencode "q=Someone suddenly grabbed my phone and ran away" \
  --data-urlencode "candidates=50" \
  --data-urlencode "limit=10"
```

| Parameter | Required | Default | Constraint |
|---|---:|---:|---|
| `q` | Yes | — | At least 2 characters |
| `candidates` | No | 50 | 1–100 vector candidates |
| `limit` | No | 10 | 1–50 final reranked results |

The response includes `query`, `retrieval`, `results`, `answer`, and `follow_up`. Full schemas and endpoint details are in [API reference](docs/api-reference.md).

## Retrieval evaluation

Start the API and then run:

```bash
python -m backend.scripts.evaluate_retrieval
```

The checked-in evaluation set contains 18 example queries with expected primary/relevant BNS sections. The script compares vector retrieval against vector retrieval plus reranking using Recall@K, Precision@K, MRR, and NDCG@K. This is a small hand-labelled benchmark, not proof of legal accuracy or general performance. See [evaluation notes](docs/evaluation.md).

## Important implementation notes and current gaps

These observations are based on the repository state inspected for this documentation:

1. **BNS scope only:** BNSS/BSA source PDFs exist, but equivalent indexed retrieval pipelines were not found in the inspected code.
2. **BNS router is not mounted:** `backend/app/routes/bns_route.py` defines `/bns` endpoints, but `main.py` currently includes only `search_router`; the BNS listing/detail endpoints are therefore not exposed by the running app.
3. **PyMuPDF is missing from backend requirements:** `extract.py` imports `pymupdf`, but `pymupdf` was not listed in `backend/requirements.txt` at inspection.
4. **Some frontend component files are commented-out scaffolding:** the active search page contains much of the actual UI logic; `SearchBar.jsx`, `SearchResult.jsx`, `SearchResults.jsx`, and `PipelineStatus.jsx` had commented-out implementations.
5. **Hard-coded frontend API URL:** `frontend/src/services/api.js` and parts of the page use `http://127.0.0.1:8000` rather than environment-based configuration.
6. **Dependency reproducibility:** backend requirements are not version-pinned.
7. **No tests were visible in the inspected tree:** add extraction, ingestion, API, retrieval, generation-failure, and response-contract tests.
8. **Legal source governance:** record authoritative source URL, Act version, retrieval date, amendment status, and extraction validation; make source citations visible in results.
9. **Generated output provenance:** keep retrieved statutory text and model-generated explanation clearly separate; preserve source section and page references.
10. **Deployment safeguards:** review rate limiting, request-size limits, API timeouts, secure secrets, privacy, logging, and production CORS settings.

The API currently reports `retrieval.candidate_count` from the requested `candidates` parameter, not from the actual number of rows returned by the database. Treat it as the requested candidate limit unless the implementation is changed.

## Responsible use and security

- Never commit `.env`, API keys, database passwords, or private case material.
- Avoid sending unnecessary personal or sensitive case details to external model providers.
- Treat model output as untrusted text and render it safely.
- Do not interpret reranker scores as probabilities or legal confidence.
- Verify every cited provision against the current official law text.
- Clearly communicate that the product is a research aid, not a lawyer or legal opinion.

## License

No repository license file was identified during inspection. Add an explicit license before inviting public reuse or contributions.

<!-- Documentation maintenance: README reviewed on 2026-12-23. -->
