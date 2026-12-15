from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ..config.database import get_db

from ..services.search_service import (
    retrieve_candidates,
    rerank_results
)

from ..services.llm_service import (
    generate_legal_answer
)

from ..services.question_service import (
    generate_follow_up_question,
)

router = APIRouter(
    prefix="/search",
    tags=["Search"]
)


@router.get("/bns/vector")
def vector_search_bns(
    q: str = Query(..., min_length=2),
    candidates: int = Query(
        10,
        ge=1,
        le=100
    ),
    db: Session = Depends(get_db)
):
    return retrieve_candidates(
        db=db,
        query=q,
        limit=candidates
    )


@router.get("/bns/rerank")
def reranked_search_bns(
    q: str = Query(..., min_length=2),
    candidates: int = Query(
        50,
        ge=1,
        le=100
    ),
    limit: int = Query(
        10,
        ge=1,
        le=50
    ),
    db: Session = Depends(get_db)
):
    vector_results = retrieve_candidates(
        db=db,
        query=q,
        limit=candidates
    )

    return rerank_results(
        query=q,
        candidates=vector_results,
        limit=limit
    )


@router.get("/bns")
def search_bns(
    q: str = Query(..., min_length=2),
    candidates: int = Query(
        50,
        ge=1,
        le=100
    ),
    limit: int = Query(
        10,
        ge=1,
        le=50
    ),
    db: Session = Depends(get_db)
):
    # -----------------------------------------
    # 1. VECTOR RETRIEVAL
    # -----------------------------------------

    vector_results = retrieve_candidates(
        db=db,
        query=q,
        limit=candidates
    )

    # -----------------------------------------
    # 2. RERANK
    # -----------------------------------------

    results = rerank_results(
        query=q,
        candidates=vector_results,
        limit=limit
    )

    # -----------------------------------------
    # 3. LLM GENERATION
    # -----------------------------------------

    answer = generate_legal_answer(
        query=q,
        sections=results
    )

    question = generate_follow_up_question(
        query=q,
        legal_analysis=answer,
        sections=results,
    )

    # -----------------------------------------
    # 4. RESPONSE
    # -----------------------------------------

    return {
        "query": q,

        "retrieval": {
            "candidate_count": candidates,
            "result_count": len(results),
        },

        "results": results,

        "answer": answer,

        "follow_up": question,
    }