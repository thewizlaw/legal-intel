# Architecture and Component Design

## System overview

Legal Intel follows a retrieval-augmented generation (RAG) design. The backend retrieves statutory sections from a PostgreSQL/pgvector store, reorders those candidates with a cross-encoder, then supplies the most relevant BNS text to two language-model tasks: legal-information synthesis and follow-up question generation.

```mermaid
flowchart LR
    subgraph Browser[Browser]
      Search[SearchPage React component]
    end
    subgraph Backend[FastAPI]
      Route[GET /search/bns]
      Embed[SentenceTransformer BGE-M3]
      Retrieve[pgvector cosine search]
      Rerank[CrossEncoder reranker]
      Answer[LLM legal synthesis]
      Followup[LLM fact question]
    end
    DB[(PostgreSQL + pgvector)]
    OR[OpenRouter API]
    Search --> Route --> Embed --> Retrieve
    Retrieve <--> DB
    Retrieve --> Rerank --> Answer
    Rerank --> Followup
    Answer --> OR
    Followup --> OR
    Answer --> Route
    Followup --> Route
    Route --> Search
```

## Frontend

- `frontend/src/main.jsx` mounts the React application.
- `frontend/src/App.jsx` renders `SearchPage`.
- `frontend/src/pages/search_page.jsx` owns the primary search state, submits requests through `searchBNS`, displays ranked results and parses the generated answer into UI sections.
- The page supports a follow-up turn: it appends the selected/free-text answer to the original query and submits the combined query again.
- `frontend/src/services/api.js` builds the query string and calls the backend at a hard-coded local base URL.

Some files under `frontend/src/components/` were commented-out component implementations when inspected. Do not treat those as active application components without checking the current branch.

## Backend application

`backend/app/main.py` creates the FastAPI app, sets local-development CORS origins, and includes `search_router`. It does not currently include `bns_route`.

`backend/app/routes/search_route.py` exposes three search modes:

- `/search/bns/vector`: embedding and vector candidate retrieval only.
- `/search/bns/rerank`: vector retrieval followed by reranking.
- `/search/bns`: full orchestration: retrieval, reranking, generated answer, and follow-up generation.

`backend/app/config/database.py` loads the repository-root `.env`, creates a SQLAlchemy engine with `pool_pre_ping=True`, and exposes a session factory/dependency.

## Retrieval and reranking

`search_service.py` lazily loads and reuses two model instances:

- Query/section encoder: `BAAI/bge-m3`.
- Pairwise reranker: `BAAI/bge-reranker-v2-m3`.

Both models are configured for CPU inference. PyTorch CPU threads are set to two. Query vectors are normalized. The SQL query excludes rows without embeddings, sorts by pgvector cosine distance, and applies the candidate limit. The service derives `vector_similarity` as `1 - distance`.

The reranker receives `[query, section_text]` pairs (section text truncated to 2,000 characters), predicts a score for each pair, sorts descending, and returns the requested top result count.

## LLM services

`llm_service.py` uses the OpenAI Python SDK with OpenRouter's API base URL and the `openrouter/free` model alias. It limits query and context sizes, includes at most ten retrieved sections, and instructs the model to use only supplied BNS provisions and state when retrieved context is insufficient.

`question_service.py` makes a separate OpenRouter call. It asks the model to identify one material factual uncertainty and return a JSON object with `needs_follow_up`, `question`, `reason`, and `options`. It strips common Markdown code fences and attempts to extract/parse a JSON object. On empty or invalid JSON, it returns a safe no-follow-up fallback.

## Persistence

`BNSSection` maps to `bns_sections`. Its `embedding` is `Vector(1024)`, matching the expected BGE-M3 vector dimension. Section number is unique and indexed. The current schema stores one `act` label, a section number, heading, body text, optional PDF page, optional source-version string, and optional embedding.

## Design boundaries

The active pipeline is BNS-focused. The PDFs for BNSS and BSA are inputs in the repository, but the inspected data model, extraction script, import/embedding scripts, and search endpoints do not implement multi-Act search. The current architecture also does not establish a production-grade legal citation/versioning workflow, user authentication, tenant isolation, or an auditable answer history.
