
from sentence_transformers import CrossEncoder, SentenceTransformer
from sqlalchemy.orm import Session
import torch

from ..models import BNSSection

EMBEDDING_MODEL = "BAAI/bge-m3"
RERANKER_MODEL = "BAAI/bge-reranker-v2-m3"

# Force CPU inference to avoid macOS MPS crashes
DEVICE = "cpu"

# Reduce CPU thread usage and memory pressure
torch.set_num_threads(2)

_embedding_model = None
_reranker = None


def get_embedding_model():
    global _embedding_model

    if _embedding_model is None:
        print("Loading BGE-M3 on CPU...")

        _embedding_model = SentenceTransformer(
            EMBEDDING_MODEL,
            device=DEVICE
        )

    return _embedding_model


def get_reranker():
    global _reranker

    if _reranker is None:
        print("Loading BGE reranker on CPU...")

        _reranker = CrossEncoder(
            RERANKER_MODEL,
            device=DEVICE,
            max_length=384
        )

    return _reranker


def retrieve_candidates(
    db: Session,
    query: str,
    limit: int = 50
):
    model = get_embedding_model()

    query_embedding = model.encode(
        query,
        normalize_embeddings=True,
        batch_size=1,
        show_progress_bar=False,
        convert_to_numpy=True
    ).tolist()

    results = (
        db.query(
            BNSSection,
            BNSSection.embedding.cosine_distance(
                query_embedding
            ).label("distance"),
        )
        .filter(BNSSection.embedding.isnot(None))
        .order_by("distance")
        .limit(limit)
        .all()
    )

    return [
        {
            "section": section.section,
            "heading": section.heading,
            "text": section.text,
            "page": section.page,
            "vector_similarity": round(
                1 - float(distance), 4
            ),
        }
        for section, distance in results
    ]


def rerank_results(
    query: str,
    candidates: list,
    limit: int = 10
):
    if not candidates:
        return []

    reranker = get_reranker()

    pairs = [
        [query, candidate["text"][:2000]]
        for candidate in candidates
    ]

    scores = reranker.predict(
        pairs,
        batch_size=2,
        show_progress_bar=False
    )

    for candidate, score in zip(candidates, scores):
        candidate["rerank_score"] = round(
            float(score), 4
        )

    candidates.sort(
        key=lambda x: x["rerank_score"],
        reverse=True
    )

    return candidates[:limit]


def search_bns(
    db: Session,
    query: str,
    candidate_limit: int = 50,
    result_limit: int = 10
):
    candidates = retrieve_candidates(
        db=db,
        query=query,
        limit=candidate_limit
    )

    return rerank_results(
        query=query,
        candidates=candidates,
        limit=result_limit
    )
