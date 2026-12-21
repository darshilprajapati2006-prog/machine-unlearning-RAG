
"""
test_schemas.py

Unit tests for document and chunk schemas
of the Machine Unlearning RAG pipeline.

Tests cover:
1. Document metadata validation
2. Document record validation
3. Chunk metadata validation
4. Chunk record validation
5. SHA-256 validation
6. Character position validation
7. Serialization and deserialization
8. Invalid input handling
"""

import pytest

from datetime import datetime, timezone
from pydantic import ValidationError

from src.ingestion.schemas import (
    DocumentMetadata,
    DocumentRecord,
    ChunkMetadata,
    ChunkRecord,
    validate_document,
    validate_chunk,
    serialize_document,
    serialize_chunk,
)


# ==================================================
# TEST DATA
# ==================================================

VALID_HASH = "a" * 64

VALID_DOCUMENT = {
    "doc_id": VALID_HASH,
    "title": "Machine Learning Research",
    "text": "Machine learning is an important field of AI.",
    "source": "research.pdf",
    "file_type": "pdf",
    "checksum": "b" * 64,
    "created_at": datetime.now(timezone.utc),
    "metadata": {
        "dataset": "research_dataset"
    }
}

VALID_CHUNK = {
    "chunk_id": "chunk_001",
    "doc_id": VALID_HASH,
    "chunk_index": 0,
    "text": "Machine learning is an important field.",
    "start_char": 0,
    "end_char": 42,
    "metadata": {}
}


# ==================================================
# 1. DOCUMENT METADATA TESTS
# ==================================================

def test_document_metadata_creation():

    metadata = DocumentMetadata()

    assert isinstance(metadata, DocumentMetadata)


def test_document_metadata_extra_information():

    metadata = DocumentMetadata(
        dataset="research_dataset"
    )

    assert metadata.dataset == "research_dataset"


# ==================================================
# 2. DOCUMENT RECORD TESTS
# ==================================================

def test_document_record_valid_creation():

    document = DocumentRecord(**VALID_DOCUMENT)

    assert isinstance(document, DocumentRecord)
    assert document.doc_id == VALID_HASH
    assert document.title == "Machine Learning Research"
    assert document.file_type == "pdf"


def test_document_record_required_fields():

    document = DocumentRecord(**VALID_DOCUMENT)

    assert document.doc_id
    assert document.title
    assert document.text
    assert document.source
    assert document.file_type
    assert document.checksum
    assert document.metadata is not None


def test_document_record_invalid_doc_id():

    data = VALID_DOCUMENT.copy()
    data["doc_id"] = "invalid_hash"

    with pytest.raises(ValidationError):
        DocumentRecord(**data)


def test_document_record_invalid_checksum():

    data = VALID_DOCUMENT.copy()
    data["checksum"] = "invalid_checksum"

    with pytest.raises(ValidationError):
        DocumentRecord(**data)


def test_document_record_invalid_hash_characters():

    data = VALID_DOCUMENT.copy()
    data["doc_id"] = "g" * 64

    with pytest.raises(ValidationError):
        DocumentRecord(**data)


def test_document_record_empty_text():

    data = VALID_DOCUMENT.copy()
    data["text"] = ""

    with pytest.raises(ValidationError):
        DocumentRecord(**data)


def test_document_record_invalid_file_type():

    data = VALID_DOCUMENT.copy()
    data["file_type"] = "docx"

    with pytest.raises(ValidationError):
        DocumentRecord(**data)


def test_document_record_preserves_metadata():

    document = DocumentRecord(**VALID_DOCUMENT)

    assert document.metadata.dataset == "research_dataset"


def test_document_record_created_at():

    document = DocumentRecord(**VALID_DOCUMENT)

    assert isinstance(document.created_at, datetime)


# ==================================================
# 3. CHUNK METADATA TESTS
# ==================================================

def test_chunk_metadata_creation():

    metadata = ChunkMetadata(
        doc_id=VALID_HASH,
        chunk_index=0
    )

    assert isinstance(metadata, ChunkMetadata)
    assert metadata.doc_id == VALID_HASH
    assert metadata.chunk_index == 0


def test_chunk_metadata_invalid_index():

    with pytest.raises(ValidationError):
        ChunkMetadata(
            doc_id=VALID_HASH,
            chunk_index=-1
        )


# ==================================================
# 4. CHUNK RECORD TESTS
# ==================================================

def test_chunk_record_valid_creation():

    chunk = ChunkRecord(**VALID_CHUNK)

    assert isinstance(chunk, ChunkRecord)
    assert chunk.chunk_id == "chunk_001"
    assert chunk.doc_id == VALID_HASH
    assert chunk.chunk_index == 0


def test_chunk_record_required_fields():

    chunk = ChunkRecord(**VALID_CHUNK)

    assert chunk.chunk_id
    assert chunk.doc_id
    assert chunk.text
    assert chunk.chunk_index >= 0
    assert chunk.start_char >= 0
    assert chunk.end_char > chunk.start_char


def test_chunk_record_empty_chunk_id():

    data = VALID_CHUNK.copy()
    data["chunk_id"] = ""

    with pytest.raises(ValidationError):
        ChunkRecord(**data)


def test_chunk_record_invalid_doc_id():

    data = VALID_CHUNK.copy()
    data["doc_id"] = "invalid_id"

    with pytest.raises(ValidationError):
        ChunkRecord(**data)


def test_chunk_record_negative_index():

    data = VALID_CHUNK.copy()
    data["chunk_index"] = -1

    with pytest.raises(ValidationError):
        ChunkRecord(**data)


def test_chunk_record_empty_text():

    data = VALID_CHUNK.copy()
    data["text"] = ""

    with pytest.raises(ValidationError):
        ChunkRecord(**data)


def test_chunk_record_negative_start_position():

    data = VALID_CHUNK.copy()
    data["start_char"] = -1

    with pytest.raises(ValidationError):
        ChunkRecord(**data)


def test_chunk_record_negative_end_position():

    data = VALID_CHUNK.copy()
    data["end_char"] = -1

    with pytest.raises(ValidationError):
        ChunkRecord(**data)


def test_chunk_record_invalid_character_positions():

    data = VALID_CHUNK.copy()
    data["start_char"] = 50
    data["end_char"] = 20

    with pytest.raises(ValidationError):
        ChunkRecord(**data)


def test_chunk_record_equal_character_positions():

    data = VALID_CHUNK.copy()
    data["start_char"] = 20
    data["end_char"] = 20

    with pytest.raises(ValidationError):
        ChunkRecord(**data)


# ==================================================
# 5. VALIDATION HELPER TESTS
# ==================================================

def test_validate_document_returns_document_record():

    result = validate_document(VALID_DOCUMENT)

    assert isinstance(result, DocumentRecord)
    assert result.doc_id == VALID_HASH


def test_validate_chunk_returns_chunk_record():

    result = validate_chunk(VALID_CHUNK)

    assert isinstance(result, ChunkRecord)
    assert result.chunk_id == "chunk_001"


def test_validate_document_invalid_input():

    data = VALID_DOCUMENT.copy()
    data["checksum"] = "wrong"

    with pytest.raises(ValidationError):
        validate_document(data)


def test_validate_chunk_invalid_input():

    data = VALID_CHUNK.copy()
    data["chunk_index"] = -5

    with pytest.raises(ValidationError):
        validate_chunk(data)


# ==================================================
# 6. SERIALIZATION TESTS
# ==================================================

def test_serialize_document_returns_dictionary():

    document = DocumentRecord(**VALID_DOCUMENT)

    result = serialize_document(document)

    assert isinstance(result, dict)
    assert result["doc_id"] == VALID_HASH


def test_serialize_chunk_returns_dictionary():

    chunk = ChunkRecord(**VALID_CHUNK)

    result = serialize_chunk(chunk)

    assert isinstance(result, dict)
    assert result["chunk_id"] == "chunk_001"


def test_serialize_document_datetime():

    document = DocumentRecord(**VALID_DOCUMENT)

    result = serialize_document(document)

    assert isinstance(result["created_at"], str)


def test_document_serialization_round_trip():

    document = DocumentRecord(**VALID_DOCUMENT)

    serialized = serialize_document(document)
    restored = validate_document(serialized)

    assert restored.doc_id == document.doc_id
    assert restored.text == document.text
    assert restored.checksum == document.checksum


def test_chunk_serialization_round_trip():

    chunk = ChunkRecord(**VALID_CHUNK)

    serialized = serialize_chunk(chunk)
    restored = validate_chunk(serialized)

    assert restored.chunk_id == chunk.chunk_id
    assert restored.doc_id == chunk.doc_id
    assert restored.text == chunk.text


# ==================================================
# 7. MAIN
# ==================================================

if __name__ == "__main__":

    pytest.main([
        __file__,
        "-v"
    ])
