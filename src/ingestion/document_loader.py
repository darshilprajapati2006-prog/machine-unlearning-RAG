
import json
from pathlib import Path
from datetime import datetime, timezone

from pypdf import PdfReader

from src.ingestion.ids import add_identifiers


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

PDF_INPUT_DIR = Path("data/raw/pdf")
TXT_INPUT_DIR = Path("data/raw/txt")

OUTPUT_DIR = Path("data/processed/extracted")

OUTPUT_FILE = OUTPUT_DIR / "documents.jsonl"
REPORT_FILE = OUTPUT_DIR / "ingestion_report.json"


# --------------------------------------------------
# 1. EXTRACT TEXT FROM PDF
# --------------------------------------------------

def extract_pdf(file_path):
    """
    Extract text from a PDF document.

    Returns extracted text and page count.
    """

    reader = PdfReader(str(file_path))

    if reader.is_encrypted:
        raise ValueError("Encrypted PDF cannot be processed.")

    extracted_pages = []

    for page_number, page in enumerate(reader.pages, start=1):

        page_text = page.extract_text() or ""

        extracted_pages.append(
            f"[Page {page_number}]\n{page_text}"
        )

    full_text = "\n\n".join(extracted_pages)

    return full_text, len(reader.pages)


# --------------------------------------------------
# 2. EXTRACT TEXT FROM TXT
# --------------------------------------------------

def extract_txt(file_path):
    """
    Read a TXT document using UTF-8 encoding.
    """

    with file_path.open(
        "r",
        encoding="utf-8-sig"
    ) as file:

        text = file.read()

    return text, None


# --------------------------------------------------
# 3. BUILD DOCUMENT RECORD
# --------------------------------------------------

def build_document(file_path, file_type):
    """
    Extract content and build a structured document.

    Uses the existing ids.py implementation
    for stable document IDs and SHA-256 checksums.
    """

    if file_type == "pdf":

        text, page_count = extract_pdf(file_path)

    elif file_type == "txt":

        text, page_count = extract_txt(file_path)

    else:

        raise ValueError(
            f"Unsupported file type: {file_type}"
        )

    # Reject documents without extractable text.
    if not text.strip():

        raise ValueError(
            "Document contains no extractable text."
        )

    document = {

        # Stable source identity for ids.py
        "_id": file_path.as_posix(),

        "title": file_path.stem,

        "source": file_path.as_posix(),

        "file_type": file_type,

        "page_count": page_count,

        "text": text,

        "metadata": {
            "source_type": "local_file",
            "filename": file_path.name,
            "extension": file_path.suffix.lower()
        }
    }

    # Reuse existing ID and checksum implementation.
    identified_document = add_identifiers(document)

    return identified_document


# --------------------------------------------------
# 4. DISCOVER INPUT DOCUMENTS
# --------------------------------------------------

def discover_documents():
    """
    Find all PDF and TXT files in their input folders.
    """

    documents = []

    if PDF_INPUT_DIR.exists():

        documents.extend(
            (file_path, "pdf")
            for file_path in sorted(
                PDF_INPUT_DIR.rglob("*")
            )
            if file_path.is_file()
            and file_path.suffix.lower() == ".pdf"
        )

    if TXT_INPUT_DIR.exists():

        documents.extend(
            (file_path, "txt")
            for file_path in sorted(
                TXT_INPUT_DIR.rglob("*")
            )
            if file_path.is_file()
            and file_path.suffix.lower() == ".txt"
        )

    return documents


# --------------------------------------------------
# 5. PROCESS ALL DOCUMENTS
# --------------------------------------------------

def process_documents():
    """
    Process PDF and TXT documents and save JSONL output.
    """

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    input_documents = discover_documents()

    processed_documents = []
    errors = []

    pdf_count = 0
    txt_count = 0

    for file_path, file_type in input_documents:

        try:

            document = build_document(
                file_path,
                file_type
            )

            processed_documents.append(document)

            if file_type == "pdf":
                pdf_count += 1

            else:
                txt_count += 1

            print(
                f"[SUCCESS] {file_path}"
            )

        except Exception as error:

            errors.append({
                "file": file_path.as_posix(),
                "file_type": file_type,
                "error": str(error)
            })

            print(
                f"[ERROR] {file_path}: {error}"
            )

    # Save successfully extracted documents.
    with OUTPUT_FILE.open(
        "w",
        encoding="utf-8"
    ) as output_file:

        for document in processed_documents:

            output_file.write(
                json.dumps(
                    document,
                    ensure_ascii=False
                ) + "\n"
            )

    # Check document ID uniqueness.
    document_ids = [
        document["doc_id"]
        for document in processed_documents
    ]

    unique_ids = set(document_ids)

    duplicate_ids = len(document_ids) - len(unique_ids)

    # Generate ingestion report.
    report = {

        "dataset": "local_research_documents",

        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),

        "input_directories": {
            "pdf": str(PDF_INPUT_DIR),
            "txt": str(TXT_INPUT_DIR)
        },

        "output_file": str(OUTPUT_FILE),

        "total_files": len(input_documents),

        "processed_files": len(processed_documents),

        "failed_files": len(errors),

        "pdf_documents": pdf_count,

        "txt_documents": txt_count,

        "unique_document_ids": len(unique_ids),

        "duplicate_document_ids": duplicate_ids,

        "id_algorithm": "SHA-256",

        "checksum_algorithm": "SHA-256",

        "status": (
            "PASSED"
            if (
                len(input_documents) > 0
                and len(errors) == 0
                and duplicate_ids == 0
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

    # Display final report.
    print("\n========== DOCUMENT INGESTION REPORT ==========")

    for key, value in report.items():

        if key != "errors":

            print(f"{key}: {value}")

    print("================================================")

    return report


# --------------------------------------------------
# 6. MAIN
# --------------------------------------------------

if __name__ == "__main__":

    process_documents()
