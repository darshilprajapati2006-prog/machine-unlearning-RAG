
"""
test_chunker.py

Unit tests for the document chunking module
of the Machine Unlearning RAG pipeline.
"""

import hashlib
import pytest

from src.ingestion.chunker import (
    generate_hash,
    split_sentences,
    split_long_sentence,
    create_chunks,
    generate_chunk_records,
)


# ==================================================
# 1. HASH GENERATION TESTS
# ==================================================

def test_generate_hash_returns_sha256():
    result = generate_hash("Machine Unlearning RAG")

    assert isinstance(result, str)
    assert len(result) == 64
    assert result == hashlib.sha256(
        "Machine Unlearning RAG".encode("utf-8")
    ).hexdigest()


def test_generate_hash_is_deterministic():
    text = "Research document"

    assert generate_hash(text) == generate_hash(text)


def test_generate_hash_changes_with_content():
    assert generate_hash("Document A") != generate_hash("Document B")


# ==================================================
# 2. SENTENCE SPLITTING TESTS
# ==================================================

def test_split_sentences_basic():
    text = "This is sentence one. This is sentence two."

    result = split_sentences(text)

    assert len(result) == 2
    assert all(sentence.strip() for sentence in result)


def test_split_sentences_multiple_sentences():
    text = (
        "Artificial Intelligence is growing. "
        "Machine learning is important. "
        "RAG improves information retrieval."
    )

    result = split_sentences(text)

    assert len(result) == 3


def test_split_sentences_single_sentence():
    text = "This is a single sentence."

    result = split_sentences(text)

    assert len(result) == 1


def test_split_sentences_empty_text():
    result = split_sentences("")

    assert result == []


# ==================================================
# 3. LONG SENTENCE SPLITTING TESTS
# ==================================================

def test_split_long_sentence_respects_max_size():
    sentence = " ".join(["research"] * 100)

    result = split_long_sentence(sentence, max_size=50)

    assert len(result) > 1
    assert all(len(part) <= 50 for part in result)


def test_split_long_sentence_short_text():
    sentence = "Short sentence."

    result = split_long_sentence(sentence, max_size=100)

    assert result == [sentence]


def test_split_long_sentence_preserves_content():
    sentence = " ".join(["machine"] * 50)

    result = split_long_sentence(sentence, max_size=40)

    reconstructed = " ".join(result)

    assert reconstructed == sentence


def test_split_long_sentence_invalid_size():
    with pytest.raises(ValueError):
        split_long_sentence("Research document", max_size=0)


# ==================================================
# 4. CHUNK CREATION TESTS
# ==================================================

def test_create_chunks_returns_list():
    text = " ".join(["machine learning"] * 200)

    result = create_chunks(
        text,
        chunk_size=200,
        overlap=30
    )

    assert isinstance(result, list)
    assert len(result) > 0


def test_create_chunks_respects_chunk_size():
    text = " ".join(["research"] * 200)

    result = create_chunks(
        text,
        chunk_size=200,
        overlap=30
    )

    assert all(len(chunk) <= 200 for chunk in result)


def test_create_chunks_empty_text():
    assert create_chunks("") == []


def test_create_chunks_whitespace_text():
    assert create_chunks("     \n\t   ") == []


def test_create_chunks_non_string_text():
    assert create_chunks(None) == []


def test_create_chunks_invalid_chunk_size():
    with pytest.raises(ValueError):
        create_chunks(
            "Research document",
            chunk_size=0,
            overlap=0
        )


def test_create_chunks_invalid_overlap():
    with pytest.raises(ValueError):
        create_chunks(
            "Research document",
            chunk_size=100,
            overlap=100
        )


def test_create_chunks_negative_overlap():
    with pytest.raises(ValueError):
        create_chunks(
            "Research document",
            chunk_size=100,
            overlap=-10
        )


def test_create_chunks_is_deterministic():
    text = " ".join(["Machine learning research"] * 100)

    first = create_chunks(
        text,
        chunk_size=200,
        overlap=30
    )

    second = create_chunks(
        text,
        chunk_size=200,
        overlap=30
    )

    assert first == second


# ==================================================
# 5. CHUNK RECORD GENERATION TESTS
# ==================================================

def test_generate_chunk_records_returns_list():

    document = {
        "doc_id": "document_001",
        "text": " ".join(["Machine learning research"] * 100),
        "title": "Research Paper",
        "source": "research.pdf",
        "dataset": "local_research_documents",
        "metadata": {
            "file_type": "pdf"
        },
        "checksum": "a" * 64
    }

    result = generate_chunk_records(document)

    assert isinstance(result, list)
    assert len(result) > 0


def test_generate_chunk_records_required_fields():

    document = {
        "doc_id": "document_002",
        "text": " ".join(["Artificial intelligence research"] * 100),
        "title": "AI Research",
        "source": "research.txt",
        "dataset": "local_research_documents",
        "metadata": {},
        "checksum": "b" * 64
    }

    records = generate_chunk_records(document)

    required_fields = {
        "chunk_id",
        "doc_id",
        "chunk_index",
        "chunk_text",
        "text",
        "title",
        "metadata"
    }

    for record in records:
        assert required_fields.issubset(record.keys())


def test_generate_chunk_records_preserves_document_id():

    document = {
        "doc_id": "document_003",
        "text": " ".join(["Machine learning research"] * 100),
        "title": "Research Paper",
        "metadata": {}
    }

    records = generate_chunk_records(document)

    assert all(
        record["doc_id"] == document["doc_id"]
        for record in records
    )


def test_generate_chunk_records_has_sequential_indexes():

    document = {
        "doc_id": "document_004",
        "text": " ".join(["Research content"] * 100),
        "title": "Research Paper",
        "metadata": {}
    }

    records = generate_chunk_records(document)

    indexes = [
        record["chunk_index"]
        for record in records
    ]

    assert indexes == list(range(len(records)))


def test_generate_chunk_records_has_unique_ids():

    document = {
        "doc_id": "document_005",
        "text": " ".join(["Artificial intelligence research"] * 100),
        "title": "AI Research",
        "metadata": {}
    }

    records = generate_chunk_records(document)

    chunk_ids = [
        record["chunk_id"]
        for record in records
    ]

    assert len(chunk_ids) == len(set(chunk_ids))


def test_generate_chunk_records_is_deterministic():

    document = {
        "doc_id": "document_006",
        "text": " ".join(["Machine learning research"] * 100),
        "title": "Research Paper",
        "metadata": {}
    }

    first = generate_chunk_records(document)
    second = generate_chunk_records(document)

    assert first == second


# ==================================================
# 6. MAIN
# ==================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
