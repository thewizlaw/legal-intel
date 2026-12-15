# API Reference

Base URL for local development: `http://127.0.0.1:8000`.

Interactive OpenAPI documentation is available from FastAPI at `/docs` while the API is running.

## `GET /`

Simple application status endpoint.

Example response:

```json
{
  "message": "Indian Legal Assistance API",
  "status": "running"
}
```

## `GET /search/bns/vector`

Performs embedding-based vector retrieval without cross-encoder reranking or LLM generation.

| Query parameter | Required | Default | Validation |
|---|---:|---:|---|
| `q` | Yes | — | Minimum length 2 |
| `candidates` | No | 10 | Integer, 1–100 |

Returns a list of retrieved section records. Each record includes `section`, `heading`, `text`, `page`, and `vector_similarity`.

## `GET /search/bns/rerank`

Retrieves vector candidates and reranks them using the cross-encoder.

| Query parameter | Required | Default | Validation |
|---|---:|---:|---|
| `q` | Yes | — | Minimum length 2 |
| `candidates` | No | 50 | Integer, 1–100 |
| `limit` | No | 10 | Integer, 1–50 |

Returned records include both `vector_similarity` and `rerank_score`.

## `GET /search/bns`

Runs the complete application pipeline.

| Query parameter | Required | Default | Validation |
|---|---:|---:|---|
| `q` | Yes | — | Minimum length 2 |
| `candidates` | No | 50 | Integer, 1–100 |
| `limit` | No | 10 | Integer, 1–50 |

Example request:

```bash
curl --get "http://127.0.0.1:8000/search/bns" \
  --data-urlencode "q=Someone stole my phone from my pocket on a bus" \
  --data-urlencode "candidates=50" \
  --data-urlencode "limit=10"
```

Response shape (illustrative values only):

```json
{
  "query": "Someone stole my phone from my pocket on a bus",
  "retrieval": {
    "candidate_count": 50,
    "result_count": 10
  },
  "results": [
    {
      "section": 303,
      "heading": "Illustrative section heading",
      "text": "Retrieved statutory text",
      "page": 120,
      "vector_similarity": 0.82,
      "rerank_score": 3.14
    }
  ],
  "answer": "Generated informational explanation",
  "follow_up": {
    "needs_follow_up": true,
    "question": "Illustrative follow-up question?",
    "reason": "The fact may distinguish potentially relevant provisions.",
    "options": ["Yes", "No", "I'm not sure"]
  }
}
```

Fields:

- `query`: query submitted to the endpoint.
- `retrieval.candidate_count`: currently echoes the requested `candidates` parameter; it is not necessarily the number of database rows returned.
- `retrieval.result_count`: number of reranked results returned.
- `results`: section metadata/text plus vector and reranker scores.
- `answer`: generated legal-information response.
- `follow_up`: generated fact-gathering object. If no question is needed or parsing fails, `needs_follow_up` is false and the text/options fields are empty.

## BNS section endpoints: currently not registered

`backend/app/routes/bns_route.py` defines `GET /bns/` and `GET /bns/{section_number}`. However, `backend/app/main.py` only registers `search_router`; these BNS routes are not available in the running FastAPI app unless the router is added to the app.
