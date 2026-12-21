
import hashlib
import json
import re

from pathlib import Path
from collections import Counter


# ==================================================
# CONFIGURATION
# ==================================================

INPUT_FILE = Path(
    "data/processed/scifact/identified_corpus.jsonl"
)

OUTPUT_DIR = Path(
    "data/processed/chunks"
)

OUTPUT_FILE = OUTPUT_DIR / "scifact_chunks.jsonl"

REPORT_FILE = OUTPUT_DIR / "chunking_report.json"

CHUNK_SIZE = 1000

CHUNK_OVERLAP = 150

DATASET_NAME = "scifact"


# ==================================================
# 1. GENERATE SHA-256 HASH
# ==================================================

def generate_hash(content):
    """Generate a SHA-256 hash."""

    return hashlib.sha256(
        content.encode("utf-8")
    ).hexdigest()


# ==================================================
# 2. SPLIT TEXT INTO SENTENCES
# ==================================================

def split_sentences(text):
    """
    Split text into sentence-like units.

    Avoid splitting at ordinary whitespace.
    """

    sentences = re.split(
        r"(?<=[.!?])\s+",
        text.strip()
    )

    return [
        sentence.strip()
        for sentence in sentences
        if sentence.strip()
    ]


# ==================================================
# 3. HANDLE VERY LONG SENTENCES
# ==================================================

def split_long_sentence(sentence, max_size):
    """
    Split sentences exceeding the chunk size
    into smaller word-based units.
    """
    if max_size <= 0:
        raise ValueError("max_size must be greater than 0")
    
    if len(sentence) <= max_size:
        return [sentence]

    words = sentence.split()

    pieces = []
    current = []

    for word in words:

        candidate = " ".join(current + [word])

        if len(candidate) <= max_size:
            current.append(word)

        else:

            if current:
                pieces.append(" ".join(current))

            current = [word]

            # Handle a single extremely long token.
            if len(word) > max_size:

                pieces.append(word[:max_size])

                remaining = word[max_size:]

                current = [remaining] if remaining else []

    if current:
        pieces.append(" ".join(current))

    return pieces


# ==================================================
# 4. CREATE TEXT CHUNKS
# ==================================================

def create_chunks(
    text,
    chunk_size=CHUNK_SIZE,
    overlap=CHUNK_OVERLAP
):
    """
    Create sentence-aware text chunks with overlap.

    Returns a list of text chunks.
    """

    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError(
            "overlap must be >= 0 and smaller than chunk_size."
        )

    if not isinstance(text, str) or not text.strip():
        return []

    sentences = split_sentences(text)

    units = []

    for sentence in sentences:

        units.extend(
            split_long_sentence(sentence, chunk_size)
        )

    chunks = []
    current = ""

    for unit in units:

        candidate = (
            current + " " + unit
            if current else unit
        )

        if len(candidate) <= chunk_size:
            current = candidate

        else:

            if current:
                chunks.append(current)

            # Preserve a small trailing overlap.
            if overlap > 0 and current:

                tail = current[-overlap:]

                # Start at a word boundary.
                if " " in tail:
                    tail = tail.split(" ", 1)[1]

                tail = tail.strip()

                if tail and len(tail) < chunk_size:
                    current = tail
                else:
                    current = ""

            else:
                current = ""

            # Add the next unit.
            if current:
                candidate = current + " " + unit
            else:
                candidate = unit

            # If overlap prevents fitting, discard
            # overlap rather than exceeding chunk_size.
            if len(candidate) > chunk_size:
                current = unit
            else:
                current = candidate

    if current:
        chunks.append(current)

    return chunks


# ==================================================
# 5. GENERATE CHUNK RECORDS
# ==================================================

def generate_chunk_records(document):
    """
    Create chunk records while preserving metadata
    and source document identity.
    """

    doc_id = document.get("doc_id")

    if not doc_id:
        raise ValueError("Missing document ID.")

    text = document.get("text")

    if not isinstance(text, str):
        raise ValueError("Invalid document text.")

    chunks = create_chunks(text)

    records = []

    for index, chunk_text in enumerate(chunks):

        chunk_identity = (
            f"{doc_id}:{index}:{chunk_text}"
        )

        chunk_id = generate_hash(chunk_identity)

        chunk_checksum = generate_hash(chunk_text)

        record = {
            "chunk_id": chunk_id,
            "doc_id": doc_id,
            "source_id": document.get("_id"),
            "dataset": DATASET_NAME,
            "chunk_index": index,
            "chunk_text": chunk_text,
            "text": chunk_text,
            "title": document.get("title", ""),
            "metadata": document.get("metadata", {}),
            "source_checksum": document.get("checksum"),
            "chunk_checksum": chunk_checksum
        }

        records.append(record)

    return records


# ==================================================
# 6. PROCESS DATASET
# ==================================================

def process_dataset():

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Dataset not found: {INPUT_FILE}"
        )

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    total_documents = 0
    processed_documents = 0
    invalid_documents = 0
    total_chunks = 0

    chunk_ids = []
    errors = []

    with INPUT_FILE.open(
        "r",
        encoding="utf-8"
    ) as input_file, OUTPUT_FILE.open(
        "w",
        encoding="utf-8"
    ) as output_file:

        for line_number, line in enumerate(
            input_file,
            start=1
        ):

            if not line.strip():
                continue

            total_documents += 1

            try:

                document = json.loads(line)

                chunk_records = generate_chunk_records(
                    document
                )

                if not chunk_records:
                    raise ValueError(
                        "Document generated zero chunks."
                    )

                for record in chunk_records:

                    output_file.write(
                        json.dumps(
                            record,
                            ensure_ascii=False
                        ) + "\n"
                    )

                    chunk_ids.append(
                        record["chunk_id"]
                    )

                total_chunks += len(chunk_records)
                processed_documents += 1

            except (
                json.JSONDecodeError,
                ValueError,
                TypeError
            ) as error:

                invalid_documents += 1

                errors.append({
                    "line": line_number,
                    "error": str(error)
                })

    # ==================================================
    # 7. DUPLICATE CHUNK CHECK
    # ==================================================

    counts = Counter(chunk_ids)

    duplicate_chunks = sum(
        1 for count in counts.values()
        if count > 1
    )

    unique_chunks = len(counts)

    # ==================================================
    # 8. GENERATE REPORT
    # ==================================================

    report = {
        "dataset": DATASET_NAME,
        "input_file": str(INPUT_FILE),
        "output_file": str(OUTPUT_FILE),
        "chunk_size_characters": CHUNK_SIZE,
        "chunk_overlap_characters": CHUNK_OVERLAP,
        "splitting_strategy": "sentence_aware",
        "total_documents": total_documents,
        "processed_documents": processed_documents,
        "invalid_documents": invalid_documents,
        "total_chunks": total_chunks,
        "unique_chunks": unique_chunks,
        "duplicate_chunks": duplicate_chunks,
        "average_chunks_per_document": (
            round(total_chunks / processed_documents, 2)
            if processed_documents else 0
        ),
        "status": (
            "PASSED"
            if (
                invalid_documents == 0
                and duplicate_chunks == 0
            )
            else "FAILED"
        ),
        "errors": errors
    }

    with REPORT_FILE.open(
        "w",
        encoding="utf-8"
    ) as report_file:

        json.dump(
            report,
            report_file,
            indent=4,
            ensure_ascii=False
        )

    # ==================================================
    # 9. PRINT REPORT
    # ==================================================

    print("\n========== DOCUMENT CHUNKING REPORT ==========")

    for key, value in report.items():

        if key != "errors":
            print(f"{key}: {value}")

    print("===============================================")


# ==================================================
# MAIN
# ==================================================

if __name__ == "__main__":
    process_dataset()
