
"""
test_ids.py

Unit tests for document ID generation and SHA-256
checksum management in the Machine Unlearning RAG pipeline.
"""

import hashlib
import json
import re

import pytest

from src.ingestion import ids


# ==================================================
# 1. TEST DOCUMENT ID GENERATION
# ==================================================

def test_generate_document_id_returns_sha256():
    """Document ID should be a 64-character SHA-256 hash."""

    document = {
        "_id": "document_001",
        "title": "Research Paper",
        "text": "Machine unlearning research."
    }

    doc_id = ids.generate_document_id(document)

    assert isinstance(doc_id, str)
    assert re.fullmatch(r"[0-9a-f]{64}", doc_id)


def test_generate_document_id_is_deterministic():
    """Same document should always generate the same ID."""

    document = {
        "_id": "document_001",
        "title": "Research Paper",
        "text": "Machine unlearning research."
    }

    first_id = ids.generate_document_id(document)
    second_id = ids.generate_document_id(document)

    assert first_id == second_id


def test_generate_document_id_uses_source_id():
    """Original source ID should determine document identity."""

    document = {
        "_id": "document_001",
        "title": "Research Paper",
        "text": "Original content."
    }

    expected = hashlib.sha256(
        f"{ids.DATASET_NAME}:document_001".encode("utf-8")
    ).hexdigest()

    assert ids.generate_document_id(document) == expected


def test_generate_document_id_fallback_without_source_id():
    """Missing source ID should use title and text."""

    document = {
        "title": "Research Paper",
        "text": "Machine unlearning research."
    }

    doc_id = ids.generate_document_id(document)

    assert re.fullmatch(r"[0-9a-f]{64}", doc_id)


def test_different_source_ids_generate_different_ids():
    """Different source IDs should produce different document IDs."""

    document_one = {
        "_id": "document_001",
        "title": "Research Paper",
        "text": "Same content."
    }

    document_two = {
        "_id": "document_002",
        "title": "Research Paper",
        "text": "Same content."
    }

    assert (
        ids.generate_document_id(document_one)
        != ids.generate_document_id(document_two)
    )


# ==================================================
# 2. TEST CHECKSUM GENERATION
# ==================================================

def test_generate_checksum_returns_sha256():
    """Checksum should be a valid SHA-256 hash."""

    document = {
        "_id": "document_001",
        "title": "Research Paper",
        "text": "Machine unlearning research."
    }

    checksum = ids.generate_checksum(document)

    assert re.fullmatch(r"[0-9a-f]{64}", checksum)


def test_generate_checksum_is_deterministic():
    """Same document content should generate the same checksum."""

    document = {
        "_id": "document_001",
        "title": "Research Paper",
        "text": "Machine unlearning research."
    }

    assert (
        ids.generate_checksum(document)
        == ids.generate_checksum(document)
    )


def test_generate_checksum_changes_with_content():
    """Modified content should produce a different checksum."""

    document_one = {
        "_id": "document_001",
        "title": "Research Paper",
        "text": "Original content."
    }

    document_two = {
        "_id": "document_001",
        "title": "Research Paper",
        "text": "Modified content."
    }

    assert (
        ids.generate_checksum(document_one)
        != ids.generate_checksum(document_two)
    )


def test_checksum_excludes_generated_fields():
    """Generated IDs and previous checksums must not affect checksum."""

    document = {
        "_id": "document_001",
        "title": "Research Paper",
        "text": "Original content."
    }

    original_checksum = ids.generate_checksum(document)

    document_with_ids = {
        **document,
        "doc_id": "a" * 64,
        "checksum": "b" * 64,
        "sha256": "c" * 64
    }

    assert (
        ids.generate_checksum(document_with_ids)
        == original_checksum
    )


# ==================================================
# 3. TEST ADD IDENTIFIERS
# ==================================================

def test_add_identifiers_adds_doc_id_and_checksum():
    """Document should contain both generated identifiers."""

    document = {
        "_id": "document_001",
        "title": "Research Paper",
        "text": "Machine unlearning research."
    }

    result = ids.add_identifiers(document)

    assert "doc_id" in result
    assert "checksum" in result

    assert re.fullmatch(r"[0-9a-f]{64}", result["doc_id"])
    assert re.fullmatch(r"[0-9a-f]{64}", result["checksum"])


def test_add_identifiers_preserves_original_data():
    """Adding identifiers should preserve document content."""

    document = {
        "_id": "document_001",
        "title": "Research Paper",
        "text": "Machine unlearning research."
    }

    result = ids.add_identifiers(document)

    assert result["_id"] == document["_id"]
    assert result["title"] == document["title"]
    assert result["text"] == document["text"]


def test_add_identifiers_does_not_modify_original():
    """Original input dictionary should remain unchanged."""

    document = {
        "_id": "document_001",
        "title": "Research Paper",
        "text": "Machine unlearning research."
    }

    original = document.copy()

    ids.add_identifiers(document)

    assert document == original


def test_add_identifiers_rejects_non_dictionary():
    """Non-dictionary documents should raise ValueError."""

    with pytest.raises(ValueError):
        ids.add_identifiers("invalid document")


def test_add_identifiers_rejects_missing_text():
    """Document without text should be rejected."""

    document = {
        "_id": "document_001",
        "title": "Research Paper"
    }

    with pytest.raises(ValueError):
        ids.add_identifiers(document)


def test_add_identifiers_rejects_non_string_text():
    """Document text must be a string."""

    document = {
        "_id": "document_001",
        "title": "Research Paper",
        "text": 12345
    }

    with pytest.raises(ValueError):
        ids.add_identifiers(document)


# ==================================================
# 4. TEST DATASET PROCESSING
# ==================================================

def test_process_dataset_creates_output_and_report(
    tmp_path,
    monkeypatch
):
    """Dataset processing should generate output and report files."""

    input_file = tmp_path / "input.jsonl"
    output_file = tmp_path / "identified.jsonl"
    report_file = tmp_path / "report.json"

    documents = [
        {
            "_id": "doc_001",
            "title": "Paper One",
            "text": "First research document."
        },
        {
            "_id": "doc_002",
            "title": "Paper Two",
            "text": "Second research document."
        }
    ]

    with input_file.open("w", encoding="utf-8") as file:
        for document in documents:
            file.write(json.dumps(document) + "\n")

    monkeypatch.setattr(ids, "OUTPUT_FILE", output_file)
    monkeypatch.setattr(ids, "REPORT_FILE", report_file)

    ids.process_dataset(input_file)

    assert output_file.exists()
    assert report_file.exists()

    with output_file.open("r", encoding="utf-8") as file:
        results = [json.loads(line) for line in file if line.strip()]

    with report_file.open("r", encoding="utf-8") as file:
        report = json.load(file)

    assert len(results) == 2
    assert report["processed_records"] == 2
    assert report["invalid_records"] == 0
    assert report["duplicate_ids"] == 0
    assert report["status"] == "PASSED"


def test_process_dataset_detects_duplicate_ids(
    tmp_path,
    monkeypatch
):
    """Duplicate source IDs should be detected."""

    input_file = tmp_path / "duplicate.jsonl"

    output_file = tmp_path / "identified.jsonl"
    report_file = tmp_path / "report.json"

    documents = [
        {
            "_id": "duplicate_001",
            "title": "Paper One",
            "text": "First document."
        },
        {
            "_id": "duplicate_001",
            "title": "Paper Two",
            "text": "Second document."
        }
    ]

    with input_file.open("w", encoding="utf-8") as file:
        for document in documents:
            file.write(json.dumps(document) + "\n")

    monkeypatch.setattr(ids, "OUTPUT_FILE", output_file)
    monkeypatch.setattr(ids, "REPORT_FILE", report_file)

    ids.process_dataset(input_file)

    with report_file.open("r", encoding="utf-8") as file:
        report = json.load(file)

    assert report["duplicate_ids"] == 1
    assert report["status"] == "FAILED"


def test_process_dataset_handles_invalid_records(
    tmp_path,
    monkeypatch
):
    """Invalid JSON and invalid documents should be counted."""

    input_file = tmp_path / "invalid.jsonl"

    output_file = tmp_path / "identified.jsonl"
    report_file = tmp_path / "report.json"

    with input_file.open("w", encoding="utf-8") as file:
        file.write(json.dumps({
            "_id": "doc_001",
            "title": "Valid Paper",
            "text": "Valid content."
        }) + "\n")

        file.write("{invalid json}\n")

        file.write(json.dumps({
            "_id": "doc_002",
            "title": "Missing Text"
        }) + "\n")

    monkeypatch.setattr(ids, "OUTPUT_FILE", output_file)
    monkeypatch.setattr(ids, "REPORT_FILE", report_file)

    ids.process_dataset(input_file)

    with report_file.open("r", encoding="utf-8") as file:
        report = json.load(file)

    assert report["processed_records"] == 1
    assert report["invalid_records"] == 2
    assert report["status"] == "FAILED"


def test_process_dataset_raises_error_for_missing_file(
    tmp_path
):
    """Missing input dataset should raise FileNotFoundError."""

    missing_file = tmp_path / "missing.jsonl"

    with pytest.raises(FileNotFoundError):
        ids.process_dataset(missing_file)


# ==================================================
# 5. MAIN
# ==================================================

if __name__ == "__main__":
    pytest.main(["-v", __file__])
