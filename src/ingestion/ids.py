
import hashlib
import json
from pathlib import Path
from collections import Counter


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

DATASET_NAME = "scifact"

INPUT_FILE = Path(
    "data/processed/scifact/cleaned_corpus.jsonl"
)

OUTPUT_FILE = Path(
    "data/processed/scifact/identified_corpus.jsonl"
)

REPORT_FILE = Path(
    "data/processed/scifact/id_management_report.json"
)


# --------------------------------------------------
# 1. GENERATE STABLE DOCUMENT ID
# --------------------------------------------------

def generate_document_id(document):
    """
    Generate a deterministic document ID.

    Prefer the original source ID.
    Fall back to content-based identity if unavailable.
    """

    source_id = document.get("_id")

    if source_id is not None and str(source_id).strip():
        identity = f"{DATASET_NAME}:{source_id}"
    else:
        identity_data = {
            "title": document.get("title", ""),
            "text": document.get("text", "")
        }

        identity = (
            DATASET_NAME + ":" +
            json.dumps(
                identity_data,
                sort_keys=True,
                ensure_ascii=False
            )
        )

    return hashlib.sha256(
        identity.encode("utf-8")
    ).hexdigest()


# --------------------------------------------------
# 2. GENERATE SHA-256 CHECKSUM
# --------------------------------------------------

def generate_checksum(document):
    """
    Generate checksum of document content.

    Excludes generated IDs and previous checksums.
    """

    content = {
        key: value
        for key, value in document.items()
        if key not in {
            "doc_id",
            "checksum",
            "sha256"
        }
    }

    canonical_content = json.dumps(
        content,
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":")
    )

    return hashlib.sha256(
        canonical_content.encode("utf-8")
    ).hexdigest()


# --------------------------------------------------
# 3. ADD ID AND CHECKSUM
# --------------------------------------------------

def add_identifiers(document):
    """
    Add stable ID and SHA-256 checksum.
    """

    if not isinstance(document, dict):
        raise ValueError("Document must be a dictionary.")

    if not isinstance(document.get("text"), str):
        raise ValueError("Document text must be a string.")

    result = document.copy()

    result["doc_id"] = generate_document_id(document)
    result["checksum"] = generate_checksum(document)

    return result


# --------------------------------------------------
# 4. PROCESS DATASET
# --------------------------------------------------

def process_dataset(input_file=INPUT_FILE):

    input_file = Path(input_file)

    if not input_file.exists():
        raise FileNotFoundError(
            f"Input dataset not found: {input_file}"
        )

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    total = 0
    invalid = 0
    documents = []
    errors = []

    with input_file.open("r", encoding="utf-8") as file:

        for line_number, line in enumerate(file, start=1):

            if not line.strip():
                continue

            try:
                document = json.loads(line)

                identified = add_identifiers(document)

                documents.append(identified)
                total += 1

            except (json.JSONDecodeError, ValueError) as error:

                invalid += 1

                errors.append({
                    "line": line_number,
                    "error": str(error)
                })

    # Check duplicate document IDs
    id_counts = Counter(
        document["doc_id"]
        for document in documents
    )

    duplicate_ids = [
        doc_id
        for doc_id, count in id_counts.items()
        if count > 1
    ]

    # Write output
    with OUTPUT_FILE.open("w", encoding="utf-8") as file:

        for document in documents:

            file.write(
                json.dumps(
                    document,
                    ensure_ascii=False
                ) + "\n"
            )

    report = {
        "dataset": DATASET_NAME,
        "input_file": str(input_file),
        "output_file": str(OUTPUT_FILE),
        "total_records": total + invalid,
        "processed_records": total,
        "invalid_records": invalid,
        "unique_document_ids": len(id_counts),
        "duplicate_ids": len(duplicate_ids),
        "duplicate_id_values": duplicate_ids,
        "checksum_algorithm": "SHA-256",
        "id_algorithm": "SHA-256",
        "status": (
            "PASSED"
            if invalid == 0 and len(duplicate_ids) == 0
            else "FAILED"
        ),
        "errors": errors
    }

    REPORT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with REPORT_FILE.open("w", encoding="utf-8") as file:

        json.dump(
            report,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\n========== DOCUMENT ID REPORT ==========")

    for key, value in report.items():
        if key not in {"errors", "duplicate_id_values"}:
            print(f"{key}: {value}")

    print("========================================")


# --------------------------------------------------
# 5. MAIN
# --------------------------------------------------

if __name__ == "__main__":
    process_dataset()
