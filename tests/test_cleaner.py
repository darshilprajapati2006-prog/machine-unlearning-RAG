
"""
test_cleaner.py

Unit tests for the text cleaning module
of the Machine Unlearning RAG pipeline.
"""

import json
import pytest

from src.ingestion.cleaner import (
    normalize_unicode,
    remove_control_characters,
    normalize_whitespace,
    clean_text,
    clean_document,
    clean_jsonl,
)


# ==================================================
# 1. UNICODE NORMALIZATION TESTS
# ==================================================

def test_normalize_unicode_nfc():
    text = "cafe\u0301"

    result = normalize_unicode(text)

    assert result == "café"


def test_normalize_unicode_preserves_normal_text():
    text = "Machine Unlearning RAG"

    assert normalize_unicode(text) == text


def test_normalize_unicode_handles_empty_string():
    assert normalize_unicode("") == ""


# ==================================================
# 2. CONTROL CHARACTER REMOVAL TESTS
# ==================================================

def test_remove_control_characters():
    text = "Hello\x00World"

    result = remove_control_characters(text)

    assert "\x00" not in result
    assert result == "HelloWorld"


def test_remove_bom_character():
    text = "\ufeffHello World"

    result = remove_control_characters(text)

    assert "\ufeff" not in result


def test_remove_zero_width_characters():
    text = "Hello\u200bWorld"

    result = remove_control_characters(text)

    assert "\u200b" not in result


def test_remove_surrogate_characters():
    text = "Hello\ud800World"

    result = remove_control_characters(text)

    assert "\ud800" not in result


# ==================================================
# 3. WHITESPACE NORMALIZATION TESTS
# ==================================================

def test_normalize_whitespace_multiple_spaces():
    text = "Machine    Unlearning     RAG"

    result = normalize_whitespace(text)

    assert result == "Machine Unlearning RAG"


def test_normalize_whitespace_newlines():
    text = "Machine\n\nUnlearning\tRAG"

    result = normalize_whitespace(text)

    assert result == "Machine Unlearning RAG"


def test_normalize_whitespace_leading_trailing():
    text = "   Machine Unlearning RAG   "

    result = normalize_whitespace(text)

    assert result == "Machine Unlearning RAG"


def test_normalize_whitespace_empty_string():
    assert normalize_whitespace("") == ""


# ==================================================
# 4. COMPLETE TEXT CLEANING TESTS
# ==================================================

def test_clean_text_removes_unwanted_characters():
    text = "\ufeff  Hello\x00   World  "

    result = clean_text(text)

    assert result == "Hello World"


def test_clean_text_preserves_readable_content():
    text = "Machine Unlearning RAG Pipeline"

    assert clean_text(text) == text


def test_clean_text_handles_none():
    assert clean_text(None) == ""


def test_clean_text_rejects_non_string():
    with pytest.raises(TypeError):
        clean_text(123)


# ==================================================
# 5. DOCUMENT CLEANING TESTS
# ==================================================

def test_clean_document_cleans_text():

    document = {
        "doc_id": "abc123",
        "title": "Research Paper",
        "text": "  Hello    World  ",
        "source": "research.pdf"
    }

    cleaned, changed = clean_document(document)

    assert cleaned["text"] == "Hello World"
    assert changed is True


def test_clean_document_preserves_metadata():

    document = {
        "doc_id": "abc123",
        "title": "Research Paper",
        "text": "Clean text",
        "source": "research.pdf",
        "checksum": "test_checksum"
    }

    cleaned, changed = clean_document(document)

    assert cleaned["doc_id"] == document["doc_id"]
    assert cleaned["title"] == document["title"]
    assert cleaned["source"] == document["source"]
    assert cleaned["checksum"] == document["checksum"]


def test_clean_document_does_not_modify_original():

    document = {
        "text": "  Hello    World  "
    }

    original = document.copy()

    cleaned, changed = clean_document(document)

    assert document == original
    assert cleaned["text"] == "Hello World"


def test_clean_document_unchanged_text():

    document = {
        "text": "Clean document text"
    }

    cleaned, changed = clean_document(document)

    assert changed is False
    assert cleaned["text"] == document["text"]


# ==================================================
# 6. JSONL CLEANING TESTS
# ==================================================

def test_clean_jsonl_creates_output_files(tmp_path):

    input_file = tmp_path / "input.jsonl"
    output_file = tmp_path / "output.jsonl"
    report_file = tmp_path / "report.json"

    documents = [
        {
            "doc_id": "doc1",
            "text": "  Hello    World  "
        },
        {
            "doc_id": "doc2",
            "text": "Clean document"
        }
    ]

    with input_file.open("w", encoding="utf-8") as file:
        for document in documents:
            file.write(json.dumps(document) + "\n")

    report = clean_jsonl(
        input_path=input_file,
        output_path=output_file,
        report_path=report_file
    )

    assert output_file.exists()
    assert report_file.exists()

    assert report["total_records"] == 2
    assert report["changed_records"] == 1
    assert report["unchanged_records"] == 1


def test_clean_jsonl_skips_blank_lines(tmp_path):

    input_file = tmp_path / "input.jsonl"
    output_file = tmp_path / "output.jsonl"
    report_file = tmp_path / "report.json"

    with input_file.open("w", encoding="utf-8") as file:
        file.write('{"text": "Hello World"}\n')
        file.write("\n")
        file.write('{"text": "Another Document"}\n')

    report = clean_jsonl(
        input_file,
        output_file,
        report_file
    )

    assert report["total_records"] == 2


def test_clean_jsonl_missing_input_file(tmp_path):

    input_file = tmp_path / "missing.jsonl"
    output_file = tmp_path / "output.jsonl"
    report_file = tmp_path / "report.json"

    with pytest.raises(FileNotFoundError):
        clean_jsonl(
            input_file,
            output_file,
            report_file
        )


def test_clean_jsonl_report_is_valid_json(tmp_path):

    input_file = tmp_path / "input.jsonl"
    output_file = tmp_path / "output.jsonl"
    report_file = tmp_path / "report.json"

    with input_file.open("w", encoding="utf-8") as file:
        file.write('{"text": "Hello World"}\n')

    clean_jsonl(
        input_file,
        output_file,
        report_file
    )

    with report_file.open("r", encoding="utf-8") as file:
        report = json.load(file)

    assert "total_records" in report
    assert "changed_records" in report
    assert "unchanged_records" in report
    assert "status" in report


# ==================================================
# 7. MAIN
# ==================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
