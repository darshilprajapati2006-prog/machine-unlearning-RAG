
"""
schemas.py

Defines standardized document and chunk schemas
for the Machine Unlearning RAG pipeline.
"""

import re

from datetime import datetime, timezone
from typing import Any, Dict, Literal

from pydantic import BaseModel, Field, ConfigDict, field_validator, model_validator


# ==================================================
# 1. DOCUMENT METADATA
# ==================================================

class DocumentMetadata(BaseModel):
    """Additional metadata associated with a document."""

    model_config = ConfigDict(extra="allow")

    file_name: str = ""
    file_extension: str = ""

    file_size_bytes: int | None = Field(
        default=None,
        ge=0
    )

    page_count: int | None = Field(
        default=None,
        ge=1
    )

    dataset: str | None = None

    extra_metadata: Dict[str, Any] = Field(
        default_factory=dict
    )


# ==================================================
# 2. DOCUMENT RECORD
# ==================================================

class DocumentRecord(BaseModel):
    """Standardized representation of a complete document."""

    model_config = ConfigDict(extra="allow")

    doc_id: str = Field(
        ...,
        min_length=64,
        max_length=64,
        description="Unique SHA-256 document ID"
    )

    title: str = Field(
        default="Untitled Document"
    )

    text: str = Field(
        ...,
        min_length=1
    )

    source: str = Field(
        ...,
        min_length=1,
        description="Original file path"
    )

    file_type: Literal["pdf", "txt", "jsonl"]

    checksum: str = Field(
        ...,
        min_length=64,
        max_length=64,
        description="SHA-256 content checksum"
    )

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    metadata: DocumentMetadata = Field(
        default_factory=DocumentMetadata
    )

    @field_validator("doc_id", "checksum")
    @classmethod
    def validate_sha256(cls, value: str) -> str:
        """Validate SHA-256 hexadecimal format."""

        if not re.fullmatch(r"[0-9a-fA-F]{64}", value):
            raise ValueError(
                "Value must be a valid 64-character SHA-256 hash."
            )

        return value


# ==================================================
# 3. CHUNK METADATA
# ==================================================

class ChunkMetadata(BaseModel):
    """Additional metadata inherited from the parent document."""

    model_config = ConfigDict(extra="allow")

    doc_id: str | None = None

    chunk_index: int | None = Field(
        default=None,
        ge=0
    )
    
    source: str | None = None

    file_type: Literal["pdf", "txt", "jsonl"] | None = None

    title: str | None = None

    checksum: str | None = None

    page_number: int | None = Field(
        default=None,
        ge=1
    )

    section: str | None = None

    extra_metadata: Dict[str, Any] = Field(
        default_factory=dict
    )


# ==================================================
# 4. CHUNK RECORD
# ==================================================

class ChunkRecord(BaseModel):
    """Standardized representation of a document chunk."""

    model_config = ConfigDict(extra="allow")

    chunk_id: str = Field(
        ...,
        min_length=1
    )

    doc_id: str = Field(
        ...,
        min_length=64,
        max_length=64
    )

    chunk_index: int = Field(
        ...,
        ge=0
    )

    text: str = Field(
        ...,
        min_length=1
    )

    start_char: int = Field(
        ...,
        ge=0
    )

    end_char: int = Field(
        ...,
        ge=0
    )

    metadata: ChunkMetadata = Field(
        default_factory=ChunkMetadata
    )

    @field_validator("doc_id")
    @classmethod
    def validate_document_id(cls, value: str) -> str:
        """Validate parent document SHA-256 ID."""

        if not re.fullmatch(r"[0-9a-fA-F]{64}", value):
            raise ValueError(
                "doc_id must be a valid SHA-256 hash."
            )

        return value

    @model_validator(mode="after")
    def validate_character_positions(self):
        """Ensure ending position is after starting position."""

        if self.end_char <= self.start_char:
            raise ValueError(
                "end_char must be greater than start_char."
            )

        return self


# ==================================================
# 5. SCHEMA VALIDATION HELPERS
# ==================================================

def validate_document(data: Dict[str, Any]) -> DocumentRecord:
    """Validate and return a document record."""

    return DocumentRecord.model_validate(data)


def validate_chunk(data: Dict[str, Any]) -> ChunkRecord:
    """Validate and return a chunk record."""

    return ChunkRecord.model_validate(data)


# ==================================================
# 6. SERIALIZATION HELPERS
# ==================================================

def serialize_document(
    document: DocumentRecord
) -> Dict[str, Any]:
    """Convert document record into a JSON-compatible dictionary."""

    return document.model_dump(mode="json")


def serialize_chunk(
    chunk: ChunkRecord
) -> Dict[str, Any]:
    """Convert chunk record into a JSON-compatible dictionary."""

    return chunk.model_dump(mode="json")


# ==================================================
# 7. MAIN
# ==================================================

if __name__ == "__main__":

    print("\n========== SCHEMA DEFINITIONS ==========")

    print("DocumentMetadata: READY")
    print("DocumentRecord: READY")
    print("ChunkMetadata: READY")
    print("ChunkRecord: READY")

    print("SHA-256 validation: ENABLED")
    print("Character position validation: ENABLED")

    print("\nAll schema definitions loaded successfully.")
    print("========================================")
