
"""
Data Validation Module
Project: Machine Unlearning RAG

Validates processed SciFact documents, extracted documents,
and generated chunks. Produces a JSON validation report.
"""

import json
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
REPORT_PATH = PROJECT_ROOT / "validation" / "data_validation_report.json"

DATA_FILES = {
    "scifact_cleaned": "data/processed/scifact/cleaned_corpus.jsonl",
    "scifact_identified": "data/processed/scifact/identified_corpus.jsonl",
    "extracted_documents": "data/processed/extracted/documents.jsonl",
    "scifact_chunks": "data/processed/chunks/scifact_chunks.jsonl",
    "local_chunks": "data/processed/chunks/local_research_chunks.jsonl",
}

SHA256_PATTERN = re.compile(r"^[a-fA-F0-9]{64}$")


def load_jsonl(path):
    """Load JSONL records and collect parsing errors."""
    records = []
    errors = []

    try:
        with path.open("r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, start=1):
                if not line.strip():
                    continue

                try:
                    records.append(json.loads(line))
                except json.JSONDecodeError as exc:
                    errors.append({
                        "line": line_number,
                        "error": str(exc),
                    })
    except OSError as exc:
        errors.append({"error": str(exc)})

    return records, errors


def check(condition, details=None):
    """Create a consistent check result."""
    return {
        "status": "PASSED" if condition else "FAILED",
        "details": details or {},
    }


def validate_jsonl_file(path):
    records, errors = load_jsonl(path)

    return records, check(
        not errors,
        {
            "records_read": len(records),
            "invalid_lines": errors,
        },
    )


def validate_required_fields(records, required_fields):
    missing_records = []

    for index, record in enumerate(records):
        if not isinstance(record, dict):
            missing_records.append(index)
            continue

        missing = [
            field for field in required_fields
            if field not in record
        ]

        if missing:
            missing_records.append({
                "record_index": index,
                "missing_fields": missing,
            })

    return check(
        not missing_records,
        {
            "required_fields": required_fields,
            "invalid_records": missing_records,
            "invalid_count": len(missing_records),
        },
    )


def validate_non_empty_text(records, text_field="text"):
    invalid = []

    for index, record in enumerate(records):
        if not isinstance(record, dict):
            invalid.append(index)
            continue

        value = record.get(text_field)

        if not isinstance(value, str) or not value.strip():
            invalid.append(index)

    return check(
        not invalid,
        {
            "text_field": text_field,
            "empty_or_invalid_count": len(invalid),
            "invalid_record_indices": invalid[:50],
        },
    )


def validate_unique_ids(records, field):
    values = [
        record.get(field)
        for record in records
        if isinstance(record, dict)
    ]

    missing_count = sum(
        not isinstance(value, str) or not value
        for value in values
    )

    valid_values = [
        value for value in values
        if isinstance(value, str) and value
    ]

    counts = Counter(valid_values)
    duplicates = {
        value: count
        for value, count in counts.items()
        if count > 1
    }

    passed = missing_count == 0 and not duplicates

    return check(
        passed,
        {
            "id_field": field,
            "total_records": len(records),
            "missing_ids": missing_count,
            "unique_ids": len(set(valid_values)),
            "duplicate_id_count": len(duplicates),
            "duplicate_examples": dict(list(duplicates.items())[:10]),
        },
    )


def validate_sha256_fields(records, fields):
    invalid = []

    for index, record in enumerate(records):
        if not isinstance(record, dict):
            continue

        for field in fields:
            value = record.get(field)

            if value is None:
                continue

            if not isinstance(value, str) or not SHA256_PATTERN.fullmatch(value):
                invalid.append({
                    "record_index": index,
                    "field": field,
                    "value": value,
                })

    return check(
        not invalid,
        {
            "fields_checked": fields,
            "invalid_count": len(invalid),
            "invalid_examples": invalid[:20],
        },
    )


def validate_metadata(records):
    invalid = []

    for index, record in enumerate(records):
        if not isinstance(record, dict):
            invalid.append(index)
            continue

        if "metadata" in record and not isinstance(record["metadata"], dict):
            invalid.append(index)

    return check(
        not invalid,
        {
            "invalid_metadata_count": len(invalid),
            "invalid_record_indices": invalid[:50],
        },
    )


def validate_chunk_records(records, chunk_type):
    required = (
        ["chunk_id", "doc_id", "chunk_index", "text",
         "start_char", "end_char", "metadata"]
        if chunk_type == "local"
        else ["chunk_id", "doc_id", "chunk_index",
              "chunk_text", "text", "metadata"]
    )

    field_check = validate_required_fields(records, required)
    text_field = "text" if chunk_type == "local" else "chunk_text"
    text_check = validate_non_empty_text(records, text_field)
    id_check = validate_unique_ids(records, "chunk_id")

    invalid_positions = []

    if chunk_type == "local":
        for index, record in enumerate(records):
            if not isinstance(record, dict):
                continue

            start = record.get("start_char")
            end = record.get("end_char")
            chunk_text = record.get("text")

            if (
                not isinstance(start, int)
                or not isinstance(end, int)
                or start < 0
                or end < start
                or not isinstance(chunk_text, str)
                or end - start != len(chunk_text)
            ):
                invalid_positions.append(index)

    position_check = check(
        not invalid_positions,
        {
            "invalid_position_count": len(invalid_positions),
            "invalid_record_indices": invalid_positions[:50],
        },
    )

    return {
        "required_fields": field_check,
        "non_empty_chunk_text": text_check,
        "unique_chunk_ids": id_check,
        "chunk_positions": position_check,
    }


def validate_dataset():
    """Run all data validation checks and return a report."""

    report = {
        "project": "Machine Unlearning RAG",
        "validation_type": "Data Validation",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "files": {},
        "summary": {
            "total_files": len(DATA_FILES),
            "existing_files": 0,
            "total_records": 0,
            "failed_checks": 0,
        },
    }

    loaded = {}

    # Step 1: File existence and JSONL integrity.
    for name, relative_path in DATA_FILES.items():
        path = PROJECT_ROOT / relative_path

        if not path.is_file():
            report["files"][name] = {
                "path": relative_path,
                "status": "FAILED",
                "checks": {
                    "file_exists": check(False, {"reason": "File not found"})
                },
            }
            report["summary"]["failed_checks"] += 1
            continue

        report["summary"]["existing_files"] += 1

        records, json_check = validate_jsonl_file(path)
        loaded[name] = records

        report["summary"]["total_records"] += len(records)

        report["files"][name] = {
            "path": relative_path,
            "record_count": len(records),
            "checks": {
                "file_exists": check(True),
                "valid_jsonl": json_check,
            },
        }

    # Step 2: Document validation.
    document_rules = {
        "scifact_cleaned": ["_id", "title", "text", "metadata"],
        "scifact_identified": [
            "_id", "title", "text", "metadata", "doc_id", "checksum"
        ],
        "extracted_documents": [
            "_id", "title", "source", "file_type", "text",
            "metadata", "doc_id", "checksum"
        ],
    }

    for name, fields in document_rules.items():
        if name not in loaded:
            continue

        records = loaded[name]
        checks = report["files"][name]["checks"]

        checks["required_fields"] = validate_required_fields(records, fields)
        checks["non_empty_text"] = validate_non_empty_text(records)
        checks["metadata_format"] = validate_metadata(records)

        if name != "scifact_cleaned":
            checks["unique_document_ids"] = validate_unique_ids(
                records, "doc_id"
            )
            checks["sha256_format"] = validate_sha256_fields(
                records, ["doc_id", "checksum"]
            )

    # Step 3: Chunk validation.
    for name, chunk_type in [
        ("scifact_chunks", "scifact"),
        ("local_chunks", "local"),
    ]:
        if name not in loaded:
            continue

        records = loaded[name]
        checks = validate_chunk_records(records, chunk_type)

        checks["sha256_format"] = validate_sha256_fields(
            records,
            ["chunk_id", "doc_id", "source_checksum", "chunk_checksum"],
        )

        report["files"][name]["checks"] = {
            **report["files"][name]["checks"],
            **checks,
        }

    # Step 4: Document reference integrity.
    reference_groups = [
        ("local_chunks", "extracted_documents"),
        ("scifact_chunks", "scifact_identified"),
    ]

    for chunk_name, document_name in reference_groups:
        if chunk_name not in loaded or document_name not in loaded:
            continue

        document_ids = {
            record.get("doc_id")
            for record in loaded[document_name]
            if isinstance(record, dict)
        }

        missing_references = [
            index
            for index, record in enumerate(loaded[chunk_name])
            if not isinstance(record, dict)
            or record.get("doc_id") not in document_ids
        ]

        report["files"][chunk_name]["checks"]["document_references"] = check(
            not missing_references,
            {
                "document_file": document_name,
                "missing_reference_count": len(missing_references),
                "invalid_chunk_indices": missing_references[:50],
            },
        )

    # Step 5: Overall status.
    for file_result in report["files"].values():
        for result in file_result.get("checks", {}).values():
            if result.get("status") == "FAILED":
                report["summary"]["failed_checks"] += 1

    report["status"] = (
        "PASSED"
        if report["summary"]["failed_checks"] == 0
        and report["summary"]["existing_files"] == len(DATA_FILES)
        else "FAILED"
    )

    return report


def save_report(report, output_path=REPORT_PATH):
    """Save validation results as formatted JSON."""
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4, ensure_ascii=False)


def main():
    report = validate_dataset()
    save_report(report)

    print("\n========== DATA VALIDATION ==========")
    print("Status:", report["status"])
    print("Files found:", report["summary"]["existing_files"])
    print("Total records:", report["summary"]["total_records"])
    print("Failed checks:", report["summary"]["failed_checks"])
    print("Report saved to:", REPORT_PATH)


if __name__ == "__main__":
    main()
