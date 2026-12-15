from sentence_transformers import SentenceTransformer
from sqlalchemy.orm import Session

from backend.app.config.database import SessionLocal
from backend.app.models import BNSSection


MODEL_NAME = "BAAI/bge-m3"


def build_embedding_text(section):
    return (
        f"Section {section.section}\n"
        f"{section.heading}\n"
        f"{section.text}"
    )


def main():
    print("Loading BGE-M3...")
    model = SentenceTransformer(MODEL_NAME)

    db: Session = SessionLocal()

    try:
        sections = (
            db.query(BNSSection)
            .order_by(BNSSection.section)
            .all()
        )

        print(f"Found {len(sections)} BNS sections.")

        texts = [
            build_embedding_text(section)
            for section in sections
        ]

        print("Generating embeddings...")

        embeddings = model.encode(
            texts,
            batch_size=8,
            normalize_embeddings=True,
            show_progress_bar=True
        )

        print("Saving embeddings...")

        for section, embedding in zip(
            sections,
            embeddings
        ):
            section.embedding = embedding.tolist()

        db.commit()

        print(
            f"✓ Stored embeddings for {len(sections)} sections."
        )

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    main()