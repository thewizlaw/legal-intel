from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..config.database import SessionLocal
from ..services.bns_service import (
    get_all_sections,
    get_section
)


router = APIRouter(
    prefix="/bns",
    tags=["BNS"]
)


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


@router.get("/")
def get_bns_sections(
    db: Session = Depends(get_db)
):
    return get_all_sections(db)


@router.get("/{section_number}")
def get_bns_section(
    section_number: int,
    db: Session = Depends(get_db)
):
    return get_section(
        db,
        section_number
    )