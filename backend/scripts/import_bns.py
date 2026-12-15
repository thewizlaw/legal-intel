import json
import sys
from pathlib import Path

sys.path.append(
    str(Path(__file__).resolve().parents[1])
)

from backend.app.config.database import SessionLocal, engine, Base
from app.models import BNSSection


JSON_PATH = (
    Path(__file__).resolve().parents[2]
    / "output"
    / "bns_sections.json"
)


def import_bns():
    print("Creating database tables...")

    Base.metadata.create_all(
        bind=engine
    )

    print(
        f"Reading: {JSON_PATH}"
    )

    with open(
        JSON_PATH,
        "r",
        encoding="utf-8"
    ) as f:
        data = json.load(f)

    print(
        f"Found {len(data)} sections."
    )

    db = SessionLocal()

    try:
        existing_count = (
            db.query(BNSSection).count()
        )

        if existing_count > 0:
            print(
                f"Database already contains "
                f"{existing_count} BNS sections."
            )

            response = input(
                "Delete existing BNS data and re-import? [y/N]: "
            )

            if response.lower() != "y":
                print("Import cancelled.")
                return

            db.query(BNSSection).delete()
            db.commit()

        sections = []

        for item in data:

            section = BNSSection(
                act=item["act"],
                section=item["section"],
                heading=item["heading"],
                page=item.get("page"),
                text=item["text"],
                source_version=item.get(
                    "source_version"
                )
            )

            sections.append(section)

        db.add_all(sections)
        db.commit()

        print(
            f"✓ Imported {len(sections)} BNS sections."
        )

    except Exception as e:
        db.rollback()

        print(
            f"✗ Import failed: {e}"
        )

        raise

    finally:
        db.close()


if __name__ == "__main__":
    import_bns()