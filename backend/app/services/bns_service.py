from fastapi import HTTPException
from sqlalchemy.orm import Session

from ..models import BNSSection


def get_all_sections(db: Session):
    return (
        db.query(BNSSection)
        .order_by(BNSSection.section)
        .all()
    )


def get_section(db: Session, section_number: int):
    section = (
        db.query(BNSSection)
        .filter(
            BNSSection.section == section_number
        )
        .first()
    )

    if not section:
        raise HTTPException(
            status_code=404,
            detail="BNS section not found"
        )

    return section