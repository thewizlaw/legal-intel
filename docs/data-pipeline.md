# Data Preparation and Ingestion

The current data pipeline creates searchable BNS section records from `data/BNS.pdf`. The other PDFs in `data/` are not included in the inspected extraction/indexing flow.

## Pipeline overview

```mermaid
flowchart TD
    PDF[data/BNS.pdf] --> EX[extract.py / PyMuPDF]
    EX --> JSON[output/bns_sections.json]
    JSON --> IMP[backend.scripts.import_bns]
    IMP --> PG[(PostgreSQL bns_sections)]
    PG --> EMB[generate_bns_embeddings.py]
    EMB --> V[(pgvector embedding column)]
    V --> API[Search API]
```

## 1. Extract PDF sections

Run from the repository root:

```bash
python -m pip install pymupdf
python extract.py
```

The script:

1. Opens `data/BNS.pdf` and extracts text page-by-page.
2. Searches for the start of the actual Act text.
3. Cleans common whitespace/page-number artefacts.
4. Removes selected back matter markers.
5. Splits the text using section-number patterns, up to section 358.
6. Retains a source PDF page number for each extracted section.
7. Derives a heading from the section text.
8. De-duplicates by section number and validates missing/duplicate/empty sections and ordering.
9. Writes an array of section objects to `output/bns_sections.json`.

Each JSON record contains `act`, `section`, `heading`, `page`, `text`, and `source_version`. The script currently writes the source-version label `As on 6th October, 2025`; confirm the source file/version before using the data for legal research.

**Dependency note:** `extract.py` imports `pymupdf`, but that package was not present in `backend/requirements.txt` at the inspected revision. Install it explicitly or add it to the requirements file.

## 2. Database setup

Create a PostgreSQL database and enable pgvector:

```sql
CREATE EXTENSION IF NOT EXISTS vector;
```

Set `DATABASE_URL` in the repository-root `.env`. The SQLAlchemy model uses a 1,024-dimension vector column:

```python
embedding = Vector(1024)
```

This dimension must match the embedding model output used by the generation and query services.

## 3. Import sections

```bash
python -m backend.scripts.import_bns
```

The importer creates tables through SQLAlchemy metadata, reads `output/bns_sections.json`, and inserts section records. If the table already contains data, it asks whether to delete existing BNS records and re-import. Declining cancels the import. Review this destructive prompt before confirming.

## 4. Generate section embeddings

```bash
python -m backend.scripts.generate_bns_embeddings
```

The script loads `BAAI/bge-m3`, builds an embedding text from section number, heading, and section body, creates normalized embeddings in batches, assigns them to rows, and commits the transaction.

## 5. Validate the index

Before using search, confirm:

- The expected BNS section records are present.
- No unexpected duplicate section numbers exist.
- The `embedding` column is populated for the sections expected to be searchable.
- The database vector dimension is compatible with BGE-M3 output.
- The source PDF and `source_version` metadata reflect the intended legal text.

## Rebuild sequence

When the source PDF changes, the logical rebuild order is:

1. Review and version the source PDF.
2. Run extraction and inspect validation output.
3. Review the generated JSON for parsing errors and page/heading correctness.
4. Import the new section data.
5. Regenerate embeddings.
6. Run retrieval evaluation and manually inspect representative queries.

Do not treat successful extraction or ingestion as proof that every statutory clause was segmented correctly. PDF parsing can introduce missing text, incorrect headings, or page-boundary errors.
