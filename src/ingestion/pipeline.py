
"""
pipeline.py

Integrates document loading, text cleaning,
document identification, chunking and schema
validation into a single ingestion pipeline.

Machine Unlearning RAG Pipeline
"""

import json
import hashlib

from pathlib import Path
from datetime import datetime, timezone

from src.ingestion.document_loader import process_documents
from src.ingestion.loaders import load_jsonl
from src.ingestion.cleaner import clean_document
from src.ingestion.ids import add_identifiers
from src.ingestion.chunker import create_chunks
from src.ingestion.schemas import (
    DocumentRecord,
    ChunkRecord,
    validate_document,
    validate_chunk,
    serialize_document,
    serialize_chunk
)


# ==================================================
# 1. CONFIGURATION
# ==================================================

EXTRACTED_FILE = Path(
    "data/processed/extracted/documents.jsonl"
)

CLEANED_FILE = Path(
    "data/processed/extracted/cleaned_documents.jsonl"
)

CHUNK_OUTPUT_DIR = Path(
    "data/processed/chunks"
)

CHUNK_OUTPUT_FILE = (
    CHUNK_OUTPUT_DIR / "local_research_chunks.jsonl"
)

REPORT_FILE = (
    CHUNK_OUTPUT_DIR / "pipeline_report.json"
)

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150


# ==================================================
# 2. GENERATE CHUNK ID
# ==================================================

def generate_chunk_id(
    doc_id: str,
    chunk_index: int,
    chunk_text: str
) -> str:
    """Generate a deterministic SHA-256 chunk ID."""

    identity = (
        f"{doc_id}:{chunk_index}:{chunk_text}"
    )

    return hashlib.sha256(
        identity.encode("utf-8")
    ).hexdigest()


# ==================================================
# 3. CLEAN AND IDENTIFY DOCUMENTS
# ==================================================

def process_documents_metadata():
    """
    Clean extracted documents, generate IDs,
    and validate document metadata.
    """

    if not EXTRACTED_FILE.is_file():
        raise FileNotFoundError(
            f"Extracted documents not found: {EXTRACTED_FILE}"
        )

    documents = load_jsonl(EXTRACTED_FILE)

    processed_documents = []

    for document in documents:

        # Clean document text.
        cleaned, _ = clean_document(document)

        if not cleaned.get("text", "").strip():
            continue

        # Generate stable document ID and checksum.
        identified = add_identifiers(cleaned)

        # Normalize metadata.
        identified["metadata"] = {
            **identified.get("metadata", {}),
            "file_name": Path(
                identified["source"]
            ).name,
            "file_extension": Path(
                identified["source"]
            ).suffix.lower(),
            "file_size_bytes": Path(
                identified["source"]
            ).stat().st_size,
            "dataset": "local_research_documents"
        }

        identified["created_at"] = (
            datetime.now(timezone.utc).isoformat()
        )

        # Validate document schema.
        validated = validate_document(identified)

        processed_documents.append(
            serialize_document(validated)
        )

    CLEANED_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with CLEANED_FILE.open(
        "w",
        encoding="utf-8"
    ) as file:

        for document in processed_documents:

            file.write(
                json.dumps(
                    document,
                    ensure_ascii=False
                ) + "\n"
            )

    return processed_documents


# ==================================================
# 4. GENERATE CHUNK RECORDS
# ==================================================

def generate_document_chunks(document):
    """
    Split a document into chunks while preserving
    document identity, metadata and character offsets.
    """

    text = document["text"]
    doc_id = document["doc_id"]

    chunks = create_chunks(
        text,
        chunk_size=CHUNK_SIZE,
        overlap=CHUNK_OVERLAP
    )

    records = []

    previous_start = 0

    for index, chunk_text in enumerate(chunks):

        # Find the chunk's original character position.
        search_start = max(
            0,
            previous_start
            if index == 0
            else previous_start + 1
        )

        start_char = text.find(
            chunk_text,
            search_start
        )

        if start_char == -1:
            raise ValueError(
                f"Could not locate chunk {index} "
                f"inside document {doc_id}."
            )

        end_char = start_char + len(chunk_text)

        previous_start = start_char

        # Generate unique chunk ID.
        chunk_id = generate_chunk_id(
            doc_id,
            index,
            chunk_text
        )

        # Inherit document metadata.
        inherited_metadata = {
            **document.get("metadata", {}),
            "source": document["source"],
            "file_type": document["file_type"],
            "title": document["title"],
            "checksum": document["checksum"]
        }

        record = {
            "chunk_id": chunk_id,
            "doc_id": doc_id,
            "chunk_index": index,
            "text": chunk_text,
            "start_char": start_char,
            "end_char": end_char,
            "metadata": inherited_metadata
        }

        # Validate chunk schema.
        validated = validate_chunk(record)

        records.append(
            serialize_chunk(validated)
        )

    return records


# ==================================================
# 5. RUN COMPLETE PIPELINE
# ==================================================

def run_pipeline():
    """
    Execute the complete document ingestion pipeline.
    """

    CHUNK_OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    print("\n========================================")
    print(" MACHINE UNLEARNING RAG PIPELINE")
    print("========================================")

    # STEP 1: PDF and TXT ingestion.
    print("\n[1/5] Loading PDF and TXT documents...")

    ingestion_report = process_documents()

    # STEP 2: Cleaning and document identification.
    print("\n[2/5] Cleaning and identifying documents...")

    documents = process_documents_metadata()

    # STEP 3: Document schema validation.
    print("\n[3/5] Validating document metadata...")

    validated_documents = [
        validate_document(document)
        for document in documents
    ]

    # STEP 4: Generate chunks.
    print("\n[4/5] Generating document chunks...")

    total_chunks = 0
    chunk_ids = set()
    errors = []

    with CHUNK_OUTPUT_FILE.open(
        "w",
        encoding="utf-8"
    ) as output_file:

        for document in validated_documents:

            try:

                records = generate_document_chunks(
                    serialize_document(document)
                )

                for record in records:

                    if record["chunk_id"] in chunk_ids:
                        raise ValueError(
                            "Duplicate chunk ID detected."
                        )

                    chunk_ids.add(record["chunk_id"])

                    output_file.write(
                        json.dumps(
                            record,
                            ensure_ascii=False
                        ) + "\n"
                    )

                    total_chunks += 1

            except (ValueError, TypeError) as error:

                errors.append({
                    "doc_id": document.doc_id,
                    "error": str(error)
                })

    # STEP 5: Generate final pipeline report.
    print("\n[5/5] Generating pipeline report...")

    report = {
        "pipeline": "Machine Unlearning RAG",
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),

        "input_documents": ingestion_report.get(
            "total_files", 0
        ),

        "processed_documents": len(
            validated_documents
        ),

        "total_chunks": total_chunks,

        "unique_chunks": len(chunk_ids),

        "chunk_size": CHUNK_SIZE,

        "chunk_overlap": CHUNK_OVERLAP,

        "output_file": str(CHUNK_OUTPUT_FILE),

        "schema_validation": "PASSED",

        "status": (
            "PASSED"
            if (
                ingestion_report.get("failed_files", 0) == 0
                and not errors
                and len(validated_documents) > 0
            )
            else "FAILED"
        ),

        "errors": errors
    }

    with REPORT_FILE.open(
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            report,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\n========== PIPELINE REPORT ==========")

    for key, value in report.items():

        if key != "errors":
            print(f"{key}: {value}")

    print("=====================================")

    return report


# ==================================================
# 6. MAIN
# ==================================================

if __name__ == "__main__":

    run_pipeline()
