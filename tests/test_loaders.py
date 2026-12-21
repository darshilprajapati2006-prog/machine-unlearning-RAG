
"""
test_loaders.py

Unit tests for SciFact dataset loading
in the Machine Unlearning RAG pipeline.
"""

import json
import pytest

from pathlib import Path

from src.ingestion.loaders import (
    load_jsonl,
    load_qrels,
    load_scifact,
)


# ==================================================
# 1. JSONL LOADER TESTS
# ==================================================

def test_load_jsonl_success(tmp_path):

    file_path = tmp_path / "corpus.jsonl"

    records = [
        {"_id": "doc1", "text": "Research document one"},
        {"_id": "doc2", "text": "Research document two"},
    ]

    with file_path.open("w", encoding="utf-8") as file:
        for record in records:
            file.write(json.dumps(record) + "\n")

    result = load_jsonl(file_path)

    assert len(result) == 2
    assert result[0]["_id"] == "doc1"
    assert result[1]["_id"] == "doc2"


def test_load_jsonl_empty_file(tmp_path):

    file_path = tmp_path / "empty.jsonl"
    file_path.write_text("", encoding="utf-8")

    assert load_jsonl(file_path) == []


def test_load_jsonl_skips_blank_lines(tmp_path):

    file_path = tmp_path / "corpus.jsonl"

    file_path.write_text(
        '{"_id": "doc1", "text": "Research"}\n'
        '\n'
        '   \n'
        '{"_id": "doc2", "text": "AI"}\n',
        encoding="utf-8"
    )

    result = load_jsonl(file_path)

    assert len(result) == 2


def test_load_jsonl_missing_file(tmp_path):

    file_path = tmp_path / "missing.jsonl"

    with pytest.raises(FileNotFoundError):
        load_jsonl(file_path)


def test_load_jsonl_invalid_json(tmp_path):

    file_path = tmp_path / "invalid.jsonl"

    file_path.write_text(
        '{"_id": "doc1"}\n'
        '{invalid json}\n',
        encoding="utf-8"
    )

    with pytest.raises(ValueError, match="line 2"):
        load_jsonl(file_path)


def test_load_jsonl_preserves_unicode(tmp_path):

    file_path = tmp_path / "unicode.jsonl"

    record = {
        "_id": "doc1",
        "text": "ગુજરાતી ભાષા અને हिंदी भाषा"
    }

    file_path.write_text(
        json.dumps(record, ensure_ascii=False) + "\n",
        encoding="utf-8"
    )

    result = load_jsonl(file_path)

    assert result[0]["text"] == record["text"]


# ==================================================
# 2. QRELS LOADER TESTS
# ==================================================

def test_load_qrels_success(tmp_path):

    file_path = tmp_path / "train.tsv"

    file_path.write_text(
        "query-id\tcorpus-id\tscore\n"
        "1\tdoc1\t2\n"
        "1\tdoc2\t1\n",
        encoding="utf-8"
    )

    result = load_qrels(file_path)

    assert len(result) == 2

    assert result[0] == {
        "query_id": "1",
        "corpus_id": "doc1",
        "score": 2
    }


def test_load_qrels_missing_file(tmp_path):

    file_path = tmp_path / "missing.tsv"

    with pytest.raises(FileNotFoundError):
        load_qrels(file_path)


def test_load_qrels_invalid_columns(tmp_path):

    file_path = tmp_path / "invalid.tsv"

    file_path.write_text(
        "query\tcorpus\trelevance\n"
        "1\tdoc1\t2\n",
        encoding="utf-8"
    )

    with pytest.raises(ValueError, match="column names"):
        load_qrels(file_path)


def test_load_qrels_empty_file_with_headers(tmp_path):

    file_path = tmp_path / "empty.tsv"

    file_path.write_text(
        "query-id\tcorpus-id\tscore\n",
        encoding="utf-8"
    )

    result = load_qrels(file_path)

    assert result == []


def test_load_qrels_converts_score_to_integer(tmp_path):

    file_path = tmp_path / "scores.tsv"

    file_path.write_text(
        "query-id\tcorpus-id\tscore\n"
        "10\tdoc10\t3\n",
        encoding="utf-8"
    )

    result = load_qrels(file_path)

    assert isinstance(result[0]["score"], int)
    assert result[0]["score"] == 3


def test_load_qrels_invalid_score(tmp_path):

    file_path = tmp_path / "invalid_score.tsv"

    file_path.write_text(
        "query-id\tcorpus-id\tscore\n"
        "1\tdoc1\tinvalid\n",
        encoding="utf-8"
    )

    with pytest.raises(ValueError):
        load_qrels(file_path)


# ==================================================
# 3. COMPLETE SCIFACT LOADER TESTS
# ==================================================

def create_scifact_dataset(tmp_path):

    data_dir = tmp_path / "scifact"

    qrels_dir = data_dir / "qrels"
    qrels_dir.mkdir(parents=True)

    # Corpus
    (data_dir / "corpus.jsonl").write_text(
        '{"_id": "doc1", "text": "Research document"}\n',
        encoding="utf-8"
    )

    # Queries
    (data_dir / "queries.jsonl").write_text(
        '{"_id": "query1", "text": "Research query"}\n',
        encoding="utf-8"
    )

    # Training relevance judgments
    (qrels_dir / "train.tsv").write_text(
        "query-id\tcorpus-id\tscore\n"
        "query1\tdoc1\t1\n",
        encoding="utf-8"
    )

    # Testing relevance judgments
    (qrels_dir / "test.tsv").write_text(
        "query-id\tcorpus-id\tscore\n"
        "query1\tdoc1\t2\n",
        encoding="utf-8"
    )

    return data_dir


def test_load_scifact_success(tmp_path):

    data_dir = create_scifact_dataset(tmp_path)

    result = load_scifact(data_dir)

    assert "corpus" in result
    assert "queries" in result
    assert "train_qrels" in result
    assert "test_qrels" in result

    assert len(result["corpus"]) == 1
    assert len(result["queries"]) == 1
    assert len(result["train_qrels"]) == 1
    assert len(result["test_qrels"]) == 1


def test_load_scifact_returns_dictionary(tmp_path):

    data_dir = create_scifact_dataset(tmp_path)

    result = load_scifact(data_dir)

    assert isinstance(result, dict)


def test_load_scifact_missing_directory(tmp_path):

    missing_dir = tmp_path / "missing_scifact"

    with pytest.raises(FileNotFoundError):
        load_scifact(missing_dir)


def test_load_scifact_missing_corpus(tmp_path):

    data_dir = tmp_path / "scifact"
    data_dir.mkdir()

    with pytest.raises(FileNotFoundError):
        load_scifact(data_dir)


def test_load_scifact_missing_qrels(tmp_path):

    data_dir = tmp_path / "scifact"

    data_dir.mkdir(parents=True)
    
    (data_dir / "corpus.jsonl").write_text(
        '{"_id": "doc1", "text": "Research"}\n',
        encoding="utf-8"
    )

    (data_dir / "queries.jsonl").write_text(
        '{"_id": "query1", "text": "AI"}\n',
        encoding="utf-8"
    )

    with pytest.raises(FileNotFoundError):
        load_scifact(data_dir)


# ==================================================
# 4. MAIN
# ==================================================

if __name__ == "__main__":

    pytest.main([
        __file__,
        "-v"
    ])
