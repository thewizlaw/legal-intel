from sqlalchemy import Column, Integer, Text, String
from .config.database import Base
from pgvector.sqlalchemy import Vector

class BNSSection(Base):
    __tablename__ = "bns_sections"

    id = Column(Integer, primary_key=True, index=True)

    act = Column(String(255), nullable=False)

    section = Column(Integer, nullable=False, unique=True, index=True)

    heading = Column(Text, nullable=False)

    page = Column(Integer, nullable=True)

    text = Column(Text, nullable=False)

    source_version = Column(
        String(100),
        nullable=True
    )

    embedding = Column(
        Vector(1024),
        nullable=True
    )