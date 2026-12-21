
import json
import pytest

from src.validation.data_validator import (
    load_jsonl,
    validate_jsonl_file,
    validate_required_fields,
    validate_non_empty_text,
    validate_unique_ids,
    validate_sha256_fields,
    validate_metadata,
    validate_chunk_records,
)


# --------------------------------------------------
# 1. JSONL VALIDATION TESTS
# --------------------------------------------------

def test_load_jsonl_success(tmp_path):
    file_path = tmp_path / "valid.jsonl"

    records = [
        {"doc_id": "doc1", "text": "Research paper"},
        {"doc_id": "doc2", "text": "Machine learning"},
    ]

    file_path.write_text(
        "\n".join(json.dumps(record) for record in records),
        encoding="utf-8"
    )

    loaded, errors = load_jsonl(file_path)

    assert len(loaded) == 2
    assert loaded[0]["doc_id"] == "doc1"
    assert errors == []


def test_load_jsonl_skips_blank_lines(tmp_path):
    file_path = tmp_path / "blank_lines.jsonl"

    file_path.write_text(
        '{"doc_id": "doc1", "text": "First"}\n'
        '\n'
        '{"doc_id": "doc2", "text": "Second"}\n',
        encoding="utf-8"
    )

    records, errors = load_jsonl(file_path)

    assert len(records) == 2
    assert errors == []


def test_load_jsonl_invalid_json(tmp_path):
    file_path = tmp_path / "invalid.jsonl"

    file_path.write_text(
        '{"doc_id": "doc1"}\n'
        'INVALID JSON\n'
        '{"doc_id": "doc2"}\n',
        encoding="utf-8"
    )

    records, errors = load_jsonl(file_path)

    assert len(records) == 2
    assert len(errors) == 1
    assert errors[0]["line"] == 2


def test_validate_jsonl_file_missing(tmp_path):
    file_path = tmp_path / "missing.jsonl"

    records, result = validate_jsonl_file(file_path)

    assert records == []
    assert result["status"] == "FAILED"
    assert len(result["details"]["invalid_lines"]) == 1


def test_validate_jsonl_file_valid(tmp_path):
    file_path = tmp_path / "valid.jsonl"

    file_path.write_text(
        '{"doc_id": "doc1", "text": "Research"}\n',
        encoding="utf-8"
    )

    records, result = validate_jsonl_file(file_path)

    assert len(records) == 1
    assert result["status"] == "PASSED"
    assert result["details"]["records_read"] == 1


# --------------------------------------------------
# 2. REQUIRED FIELD VALIDATION
# --------------------------------------------------

def test_validate_required_fields_success():
    records = [
        {"doc_id": "doc1", "text": "Research"},
        {"doc_id": "doc2", "text": "AI"},
    ]

    result = validate_required_fields(
        records,
        ["doc_id", "text"]
    )

    assert result["status"] == "PASSED"
    assert result["details"]["invalid_count"] == 0


def test_validate_required_fields_missing():
    records = [
        {"doc_id": "doc1", "text": "Research"},
        {"doc_id": "doc2"},
    ]

    result = validate_required_fields(
        records,
        ["doc_id", "text"]
    )

    assert result["status"] == "FAILED"
    assert result["details"]["invalid_count"] == 1


# --------------------------------------------------
# 3. DUPLICATE ID VALIDATION
# --------------------------------------------------

def test_validate_unique_ids_success():
    records = [
        {"doc_id": "doc1"},
        {"doc_id": "doc2"},
        {"doc_id": "doc3"},
    ]

    result = validate_unique_ids(records, "doc_id")

    assert result["status"] == "PASSED"
    assert result["details"]["unique_ids"] == 3
    assert result["details"]["duplicate_id_count"] == 0


def test_validate_unique_ids_detects_duplicates():
    records = [
        {"doc_id": "doc1"},
        {"doc_id": "doc2"},
        {"doc_id": "doc1"},
    ]

    result = validate_unique_ids(records, "doc_id")

    assert result["status"] == "FAILED"
    assert result["details"]["duplicate_id_count"] == 1
    assert result["details"]["duplicate_examples"]["doc1"] == 2


def test_validate_unique_ids_detects_missing_ids():
    records = [
        {"doc_id": "doc1"},
        {"doc_id": ""},
        {"doc_id": None},
    ]

    result = validate_unique_ids(records, "doc_id")

    assert result["status"] == "FAILED"
    assert result["details"]["missing_ids"] == 2


# --------------------------------------------------
# 4. EMPTY TEXT VALIDATION
# --------------------------------------------------

def test_validate_non_empty_text_success():
    records = [
        {"text": "Research paper"},
        {"text": "Machine learning"},
    ]

    result = validate_non_empty_text(records)

    assert result["status"] == "PASSED"
    assert result["details"]["empty_or_invalid_count"] == 0


def test_validate_non_empty_text_detects_empty():
    records = [
        {"text": "Research"},
        {"text": ""},
        {"text": "   "},
    ]

    result = validate_non_empty_text(records)

    assert result["status"] == "FAILED"
    assert result["details"]["empty_or_invalid_count"] == 2


def test_validate_non_empty_text_detects_invalid_type():
    records = [
        {"text": "Valid text"},
        {"text": None},
        {"text": 123},
    ]

    result = validate_non_empty_text(records)

    assert result["status"] == "FAILED"
    assert result["details"]["empty_or_invalid_count"] == 2


# --------------------------------------------------
# 5. SHA-256 CHECKSUM VALIDATION
# --------------------------------------------------

def test_validate_sha256_fields_valid():
    records = [
        {
            "doc_id": "a" * 64,
            "checksum": "b" * 64,
        }
    ]

    result = validate_sha256_fields(
        records,
        ["doc_id", "checksum"]
    )

    assert result["status"] == "PASSED"
    assert result["details"]["invalid_count"] == 0


def test_validate_sha256_fields_invalid_length():
    records = [
        {
            "doc_id": "a" * 32,
            "checksum": "b" * 64,
        }
    ]

    result = validate_sha256_fields(
        records,
        ["doc_id", "checksum"]
    )

    assert result["status"] == "FAILED"
    assert result["details"]["invalid_count"] == 1


def test_validate_sha256_fields_invalid_characters():
    records = [
        {
            "doc_id": "g" * 64,
            "checksum": "b" * 64,
        }
    ]

    result = validate_sha256_fields(
        records,
        ["doc_id", "checksum"]
    )

    assert result["status"] == "FAILED"
    assert result["details"]["invalid_count"] == 1


def test_validate_sha256_fields_accepts_uppercase():
    records = [
        {
            "doc_id": "A" * 64,
        }
    ]

    result = validate_sha256_fields(records, ["doc_id"])

    assert result["status"] == "PASSED"


# --------------------------------------------------
# 6. METADATA VALIDATION
# --------------------------------------------------

def test_validate_metadata_success():
    records = [
        {"text": "Research", "metadata": {"source": "paper.pdf"}},
        {"text": "AI", "metadata": {}},
    ]

    result = validate_metadata(records)

    assert result["status"] == "PASSED"


def test_validate_metadata_invalid_type():
    records = [
        {"text": "Research", "metadata": "invalid"},
    ]

    result = validate_metadata(records)

    assert result["status"] == "FAILED"
    assert result["details"]["invalid_metadata_count"] == 1


# --------------------------------------------------
# 7. CHUNK VALIDATION
# --------------------------------------------------

def test_validate_local_chunk_success():
    chunk_text = "Research paper"

    records = [
        {
            "chunk_id": "a" * 64,
            "doc_id": "b" * 64,
            "chunk_index": 0,
            "text": chunk_text,
            "start_char": 0,
            "end_char": len(chunk_text),
            "metadata": {"source": "paper.pdf"},
        }
    ]

    result = validate_chunk_records(records, "local")

    assert result["required_fields"]["status"] == "PASSED"
    assert result["non_empty_chunk_text"]["status"] == "PASSED"
    assert result["unique_chunk_ids"]["status"] == "PASSED"
    assert result["chunk_positions"]["status"] == "PASSED"


def test_validate_local_chunk_invalid_positions():
    records = [
        {
            "chunk_id": "a" * 64,
            "doc_id": "b" * 64,
            "chunk_index": 0,
            "text": "Research paper",
            "start_char": 0,
            "end_char": 5,
            "metadata": {},
        }
    ]

    result = validate_chunk_records(records, "local")

    assert result["chunk_positions"]["status"] == "FAILED"
    assert result["chunk_positions"]["details"]["invalid_position_count"] == 1


def test_validate_local_chunk_missing_fields():
    records = [
        {
            "chunk_id": "a" * 64,
            "doc_id": "b" * 64,
            "text": "Research",
        }
    ]

    result = validate_chunk_records(records, "local")

    assert result["required_fields"]["status"] == "FAILED"


def test_validate_scifact_chunk_success():
    records = [
        {
            "chunk_id": "a" * 64,
            "doc_id": "b" * 64,
            "chunk_index": 0,
            "chunk_text": "Scientific research",
            "text": "Scientific research",
            "metadata": {},
        }
    ]

    result = validate_chunk_records(records, "scifact")

    assert result["required_fields"]["status"] == "PASSED"
    assert result["non_empty_chunk_text"]["status"] == "PASSED"
    assert result["unique_chunk_ids"]["status"] == "PASSED"
    assert result["chunk_positions"]["status"] == "PASSED"


def test_validate_chunk_detects_duplicate_ids():
    records = [
        {
            "chunk_id": "same_id",
            "doc_id": "doc1",
            "chunk_index": 0,
            "chunk_text": "First chunk",
            "text": "First chunk",
            "metadata": {},
        },
        {
            "chunk_id": "same_id",
            "doc_id": "doc2",
            "chunk_index": 1,
            "chunk_text": "Second chunk",
            "text": "Second chunk",
            "metadata": {},
        },
    ]

    result = validate_chunk_records(records, "scifact")

    assert result["unique_chunk_ids"]["status"] == "FAILED"
    assert result["unique_chunk_ids"]["details"]["duplicate_id_count"] == 1
