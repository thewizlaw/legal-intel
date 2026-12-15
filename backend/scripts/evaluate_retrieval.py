import json
import math
import requests
from pathlib import Path


# ============================================================
# CONFIGURATION
# ============================================================

BASE_URL = "http://127.0.0.1:8000"

QUERY_FILE = Path(__file__).with_name(
    "evaluation_queries.json"
)

VECTOR_CANDIDATES = 50
RERANK_CANDIDATES = 50

TOP_K = 10


# ============================================================
# BASIC HELPERS
# ============================================================

def rank_of(results, section):
    """
    Return the 1-based rank of a section.

    Example:
        [303, 309, 304]

        rank_of(..., 303) -> 1
        rank_of(..., 304) -> 3
        rank_of(..., 999) -> None
    """

    for rank, result in enumerate(results, start=1):
        if result["section"] == section:
            return rank

    return None


# ============================================================
# RECALL
# ============================================================

def recall_at_k(results, relevant_sections, k):
    """
    True Recall@K.

    Recall@K =
        relevant documents retrieved in Top-K
        -------------------------------------
        total relevant documents

    Example:

        Relevant = [303, 304]

        Top 5 = [303, 309, 314, 111, 335]

        Recall@5 = 1 / 2 = 0.5
    """

    relevant = set(relevant_sections)

    if not relevant:
        return 0.0

    top_k = results[:k]

    retrieved = {
        result["section"]
        for result in top_k
    }

    hits = retrieved.intersection(relevant)

    return len(hits) / len(relevant)


# ============================================================
# PRECISION
# ============================================================

def precision_at_k(results, relevant_sections, k):
    """
    Precision@K.

    Precision@K =
        relevant documents in Top-K
        ---------------------------
        K
    """

    relevant = set(relevant_sections)

    top_k = results[:k]

    if not top_k:
        return 0.0

    hits = sum(
        1
        for result in top_k
        if result["section"] in relevant
    )

    return hits / len(top_k)


# ============================================================
# MRR
# ============================================================

def mrr(results, primary_section):
    """
    Reciprocal rank of the PRIMARY expected section.

    Rank 1 -> 1.000
    Rank 2 -> 0.500
    Rank 3 -> 0.333
    Rank 4 -> 0.250
    """

    rank = rank_of(
        results,
        primary_section
    )

    if rank is None:
        return 0.0

    return 1.0 / rank


# ============================================================
# DCG
# ============================================================

def dcg_at_k(results, relevant_sections, k):
    """
    Discounted Cumulative Gain.

    Relevant result:
        relevance = 1

    Non-relevant:
        relevance = 0

    Higher-ranked relevant results receive
    a larger contribution.
    """

    relevant = set(relevant_sections)

    score = 0.0

    for rank, result in enumerate(
        results[:k],
        start=1
    ):

        if result["section"] in relevant:

            score += (
                1.0 /
                math.log2(rank + 1)
            )

    return score


# ============================================================
# NDCG
# ============================================================

def ndcg_at_k(results, relevant_sections, k):
    """
    Normalized Discounted Cumulative Gain.

    Measures whether relevant documents
    are placed near the top.
    """

    actual_dcg = dcg_at_k(
        results,
        relevant_sections,
        k
    )

    # Ideal ranking:
    # put every relevant section first.
    ideal_results = [
        {
            "section": section
        }
        for section in relevant_sections
    ]

    ideal_dcg = dcg_at_k(
        ideal_results,
        relevant_sections,
        min(
            k,
            len(relevant_sections)
        )
    )

    if ideal_dcg == 0:
        return 0.0

    return actual_dcg / ideal_dcg


# ============================================================
# API REQUESTS
# ============================================================

def request_vector(query):
    """
    Retrieve Top-50 candidates using BGE-M3.

    IMPORTANT:
    We intentionally retrieve 50 here so that
    vector search and reranking start from the
    same candidate pool.
    """

    response = requests.get(
        f"{BASE_URL}/search/bns/vector",

        params={
            "q": query,
            "candidates": VECTOR_CANDIDATES
        },

        timeout=300,
    )

    response.raise_for_status()

    return response.json()


def request_reranker(query):
    """
    Retrieve Top-50 using BGE-M3 and then
    rerank them using the reranker endpoint.
    """

    response = requests.get(
        f"{BASE_URL}/search/bns/rerank",

        params={
            "q": query,
            "candidates": RERANK_CANDIDATES,
            "limit": TOP_K
        },

        timeout=300,
    )

    response.raise_for_status()

    return response.json()


# ============================================================
# EVALUATE RESULT SET
# ============================================================

def evaluate(results, case):
    """
    Calculate all retrieval metrics for one query.
    """

    relevant_sections = case[
        "relevant_sections"
    ]

    primary_section = case[
        "primary_section"
    ]

    return {

        "recall@5": recall_at_k(
            results,
            relevant_sections,
            5
        ),

        "recall@10": recall_at_k(
            results,
            relevant_sections,
            10
        ),

        "precision@5": precision_at_k(
            results,
            relevant_sections,
            5
        ),

        "precision@10": precision_at_k(
            results,
            relevant_sections,
            10
        ),

        "mrr": mrr(
            results,
            primary_section
        ),

        "ndcg@5": ndcg_at_k(
            results,
            relevant_sections,
            5
        ),

        "ndcg@10": ndcg_at_k(
            results,
            relevant_sections,
            10
        ),

        "primary_rank": rank_of(
            results,
            primary_section
        ),
    }


# ============================================================
# PRINT RESULT LIST
# ============================================================

def print_results(
    title,
    results,
    primary_section,
    relevant_sections
):

    print()
    print(title)

    relevant = set(
        relevant_sections
    )

    for rank, item in enumerate(
        results[:TOP_K],
        start=1
    ):

        section = item["section"]

        # ----------------------------
        # Marker
        # ----------------------------

        if section == primary_section:

            marker = "  <-- PRIMARY"

        elif section in relevant:

            marker = "  <-- RELEVANT"

        else:

            marker = ""

        # ----------------------------
        # Scores
        # ----------------------------

        scores = []

        if "vector_similarity" in item:

            scores.append(
                f"BGE={item['vector_similarity']}"
            )

        if "rerank_score" in item:

            scores.append(
                f"Reranker={item['rerank_score']}"
            )

        score_text = " | ".join(
            scores
        )

        print(
            f"{rank:2}. "
            f"Section {section:>3} | "
            f"{item['heading']} | "
            f"{score_text}"
            f"{marker}"
        )


# ============================================================
# AVERAGE
# ============================================================

def average(rows, key):

    if not rows:
        return 0.0

    return sum(
        row[key]
        for row in rows
    ) / len(rows)


# ============================================================
# RANK IMPROVEMENT
# ============================================================

def rank_change(
    vector_rank,
    rerank_rank
):
    """
    Positive number = reranker improved rank.

    Example:

        Vector = 5
        Reranker = 2

        change = +3
    """

    if vector_rank is None:
        return None

    if rerank_rank is None:
        return None

    return vector_rank - rerank_rank


# ============================================================
# MAIN
# ============================================================

def main():

    # --------------------------------------------------------
    # Load evaluation dataset
    # --------------------------------------------------------

    with open(
        QUERY_FILE,
        encoding="utf-8"
    ) as file:

        cases = json.load(file)

    vector_rows = []
    rerank_rows = []

    print()
    print("=" * 100)
    print("BNS RETRIEVAL EVALUATION")
    print("=" * 100)

    print(
        f"\nEvaluation queries : {len(cases)}"
    )

    print(
        f"Vector candidates  : {VECTOR_CANDIDATES}"
    )

    print(
        f"Reranker candidates: {RERANK_CANDIDATES}"
    )

    print(
        f"Final results      : {TOP_K}"
    )

    # ========================================================
    # EACH QUERY
    # ========================================================

    for case in cases:

        print()
        print("=" * 100)

        print(
            f"QUERY {case['id']}:"
        )

        print(
            case["query"]
        )

        print()

        print(
            f"Primary expected : "
            f"{case['primary_section']}"
        )

        print(
            f"Relevant        : "
            f"{case['relevant_sections']}"
        )

        # ====================================================
        # VECTOR SEARCH
        # ====================================================

        print()
        print("-" * 100)

        print(
            "Running BGE-M3 vector search..."
        )

        vector_results = request_vector(
            case["query"]
        )

        vector_metrics = evaluate(
            vector_results,
            case
        )

        vector_rows.append(
            vector_metrics
        )

        print_results(
            "BGE-M3 VECTOR SEARCH",
            vector_results,
            case["primary_section"],
            case["relevant_sections"]
        )

        print()

        print(
            "Vector metrics:"
        )

        print(
            f"Recall@5={vector_metrics['recall@5']:.3f}  "
            f"Recall@10={vector_metrics['recall@10']:.3f}  "
            f"Precision@5={vector_metrics['precision@5']:.3f}  "
            f"Precision@10={vector_metrics['precision@10']:.3f}  "
            f"MRR={vector_metrics['mrr']:.3f}  "
            f"NDCG@5={vector_metrics['ndcg@5']:.3f}  "
            f"NDCG@10={vector_metrics['ndcg@10']:.3f}  "
            f"PrimaryRank={vector_metrics['primary_rank']}"
        )

        # ====================================================
        # RERANKER
        # ====================================================

        print()
        print("-" * 100)

        print(
            "Running BGE-M3 + reranker..."
        )

        reranked_results = request_reranker(
            case["query"]
        )

        rerank_metrics = evaluate(
            reranked_results,
            case
        )

        rerank_rows.append(
            rerank_metrics
        )

        print_results(
            "BGE-M3 + RERANKER",
            reranked_results,
            case["primary_section"],
            case["relevant_sections"]
        )

        print()

        print(
            "Reranker metrics:"
        )

        print(
            f"Recall@5={rerank_metrics['recall@5']:.3f}  "
            f"Recall@10={rerank_metrics['recall@10']:.3f}  "
            f"Precision@5={rerank_metrics['precision@5']:.3f}  "
            f"Precision@10={rerank_metrics['precision@10']:.3f}  "
            f"MRR={rerank_metrics['mrr']:.3f}  "
            f"NDCG@5={rerank_metrics['ndcg@5']:.3f}  "
            f"NDCG@10={rerank_metrics['ndcg@10']:.3f}  "
            f"PrimaryRank={rerank_metrics['primary_rank']}"
        )

        # ====================================================
        # RANK CHANGE
        # ====================================================

        change = rank_change(
            vector_metrics["primary_rank"],
            rerank_metrics["primary_rank"]
        )

        if change is not None:

            if change > 0:

                print(
                    f"\nReranker improved primary rank "
                    f"by {change} position(s)."
                )

            elif change < 0:

                print(
                    f"\nReranker worsened primary rank "
                    f"by {abs(change)} position(s)."
                )

            else:

                print(
                    "\nReranker did not change "
                    "the primary rank."
                )


    # ========================================================
    # FINAL COMPARISON
    # ========================================================

    print()
    print()
    print("=" * 100)
    print("FINAL COMPARISON")
    print("=" * 100)

    print()

    print(
        f"{'Metric':<18}"
        f"{'BGE-M3':>15}"
        f"{'BGE + Reranker':>22}"
        f"{'Change':>15}"
    )

    print("-" * 75)

    metrics = (
        "recall@5",
        "recall@10",
        "precision@5",
        "precision@10",
        "mrr",
        "ndcg@5",
        "ndcg@10",
    )

    for metric in metrics:

        vector_avg = average(
            vector_rows,
            metric
        )

        rerank_avg = average(
            rerank_rows,
            metric
        )

        change = (
            rerank_avg -
            vector_avg
        )

        sign = "+" if change >= 0 else ""

        print(
            f"{metric:<18}"
            f"{vector_avg:>15.3f}"
            f"{rerank_avg:>22.3f}"
            f"{sign}{change:>14.3f}"
        )


    # ========================================================
    # PRIMARY SECTION RANK
    # ========================================================

    print()
    print("=" * 100)
    print("PER-QUERY PRIMARY SECTION RANK")
    print("=" * 100)

    print()

    print(
        f"{'ID':<6}"
        f"{'Expected':<12}"
        f"{'Vector':<15}"
        f"{'Reranker':<15}"
        f"{'Change':<10}"
    )

    print("-" * 60)

    for case, vector, rerank in zip(
        cases,
        vector_rows,
        rerank_rows
    ):

        vector_rank = (
            vector["primary_rank"]
            if vector["primary_rank"]
            else "NOT FOUND"
        )

        rerank_rank = (
            rerank["primary_rank"]
            if rerank["primary_rank"]
            else "NOT FOUND"
        )

        if (
            isinstance(vector_rank, int)
            and isinstance(rerank_rank, int)
        ):

            change = (
                vector_rank -
                rerank_rank
            )

            change_text = (
                f"+{change}"
                if change > 0
                else str(change)
            )

        else:

            change_text = "-"

        print(
            f"{case['id']:<6}"
            f"{case['primary_section']:<12}"
            f"{str(vector_rank):<15}"
            f"{str(rerank_rank):<15}"
            f"{change_text:<10}"
        )


    # ========================================================
    # SUMMARY
    # ========================================================

    vector_mrr = average(
        vector_rows,
        "mrr"
    )

    rerank_mrr = average(
        rerank_rows,
        "mrr"
    )

    vector_ndcg = average(
        vector_rows,
        "ndcg@10"
    )

    rerank_ndcg = average(
        rerank_rows,
        "ndcg@10"
    )

    print()
    print("=" * 100)
    print("SUMMARY")
    print("=" * 100)

    print()

    if rerank_mrr > vector_mrr:

        print(
            "✓ Reranker improved average MRR."
        )

    elif rerank_mrr < vector_mrr:

        print(
            "⚠ Reranker reduced average MRR."
        )

    else:

        print(
            "→ Reranker produced the same average MRR."
        )


    if rerank_ndcg > vector_ndcg:

        print(
            "✓ Reranker improved NDCG@10."
        )

    elif rerank_ndcg < vector_ndcg:

        print(
            "⚠ Reranker reduced NDCG@10."
        )

    else:

        print(
            "→ Reranker produced the same NDCG@10."
        )

    print()
    print(
        "Evaluation complete."
    )
    print()


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()