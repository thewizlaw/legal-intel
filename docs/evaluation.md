# Retrieval Evaluation

The repository includes a small benchmark in `backend/scripts/evaluation_queries.json` and an evaluation runner in `backend/scripts/evaluate_retrieval.py`.

## Dataset

The inspected JSON file contains 18 scenario-style queries. Each record provides:

- `id`: case identifier.
- `query`: natural-language situation.
- `primary_section`: expected primary section.
- `relevant_sections`: set of sections treated as relevant for the query.

The cases cover several BNS subject areas, including property offences, threats/robbery-related scenarios, breach of trust, cheating, forgery, homicide/attempt, bodily injury, and offences against women. This is a manually curated test set, not an exhaustive legal benchmark.

## Metrics implemented

The runner computes metrics for both vector-only results and reranked results:

- **Recall@K:** fraction of labelled relevant sections present in the top K.
- **Precision@K:** fraction of top-K results labelled relevant.
- **MRR:** reciprocal rank of the expected primary section.
- **NDCG@K:** discounted gain for the binary relevant/not-relevant labels, normalized against the ideal order.
- **Primary section rank:** rank of the primary expected section, or not found.

The script reports values at K=5 and K=10 where applicable and compares average vector-only metrics with reranked metrics.

## Run the benchmark

Start the backend first, then run from the repository root:

```bash
python -m backend.scripts.evaluate_retrieval
```

The script calls `/search/bns/vector` and `/search/bns/rerank` at `http://127.0.0.1:8000`, requesting 50 vector candidates and a top 10 reranked list. The benchmark therefore needs the database populated and embeddings generated.

## Interpreting results

- A higher Recall@K means more labelled relevant sections appear in the first K results.
- A higher Precision@K means a larger share of the first K results are labelled relevant.
- A higher MRR means the primary expected section tends to appear closer to rank one.
- A higher NDCG@K means relevant sections are placed earlier in the ranking.
- A reranker can improve one metric and reduce another; examine per-query ranks, not only averages.

Do not read vector similarity or reranker scores as calibrated probabilities. The benchmark measures agreement with the hand labels; it does not measure whether the generated legal explanation is correct, whether the source law is current, or whether the system is fit for legal decision-making.

## Improving the evaluation process

1. Have domain-qualified reviewers validate primary and relevant section labels.
2. Increase query diversity and include ambiguous, multi-section, and no-good-match cases.
3. Keep a held-out test set that is not used for tuning.
4. Record the Act source/version, embedding model, reranker model, generation model, and code commit for each run.
5. Evaluate the answer-generation stage separately for citation faithfulness, unsupported claims, completeness, and abstention.
6. Include regression cases for empty retrieval, provider outage, malformed LLM JSON, very long queries, and source changes.
7. Report sample count and confidence intervals where appropriate; avoid presenting a small benchmark as a universal accuracy percentage.
