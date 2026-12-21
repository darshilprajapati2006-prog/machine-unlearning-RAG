
import json
import pytest

from src.ingestion import pipeline


# ==================================================
# TEST 1: CHUNK ID GENERATION
# ==================================================

def test_generate_chunk_id_is_deterministic():
    doc_id = "a" * 64
    chunk_text = "Machine learning research"

    id1 = pipeline.generate_chunk_id(doc_id, 0, chunk_text)
    id2 = pipeline.generate_chunk_id(doc_id, 0, chunk_text)

    assert id1 == id2
    assert len(id1) == 64


def test_generate_chunk_id_changes_with_content():
    doc_id = "a" * 64

    id1 = pipeline.generate_chunk_id(doc_id, 0, "First text")
    id2 = pipeline.generate_chunk_id(doc_id, 0, "Second text")

    assert id1 != id2


def test_generate_chunk_id_changes_with_index():
    doc_id = "a" * 64
    chunk_text = "Research text"

    id1 = pipeline.generate_chunk_id(doc_id, 0, chunk_text)
    id2 = pipeline.generate_chunk_id(doc_id, 1, chunk_text)

    assert id1 != id2


# ==================================================
# TEST 2: DOCUMENT CHUNK GENERATION
# ==================================================

def test_generate_document_chunks_success(monkeypatch):

    document = {
        "doc_id": "a" * 64,
        "text": "First research section. Second research section.",
        "source": "research.txt",
        "file_type": "txt",
        "title": "Research Paper",
        "checksum": "b" * 64,
        "metadata": {"dataset": "test"}
    }

    monkeypatch.setattr(
        pipeline,
        "create_chunks",
        lambda text, chunk_size, overlap: [
            "First research section.",
            "Second research section."
        ]
    )

    monkeypatch.setattr(
        pipeline,
        "validate_chunk",
        lambda record: record
    )

    monkeypatch.setattr(
        pipeline,
        "serialize_chunk",
        lambda record: record
    )

    records = pipeline.generate_document_chunks(document)

    assert len(records) == 2

    assert records[0]["doc_id"] == document["doc_id"]
    assert records[0]["chunk_index"] == 0
    assert records[1]["chunk_index"] == 1

    assert records[0]["text"] == "First research section."
    assert records[1]["text"] == "Second research section."

    assert records[0]["start_char"] == 0
    assert records[0]["end_char"] == len("First research section.")

    assert records[1]["start_char"] == len("First research section. ")
    assert records[1]["end_char"] == len(document["text"])

    assert records[0]["metadata"]["source"] == "research.txt"
    assert records[0]["metadata"]["title"] == "Research Paper"


def test_generate_document_chunks_empty_document(monkeypatch):

    document = {
        "doc_id": "a" * 64,
        "text": "",
        "source": "research.txt",
        "file_type": "txt",
        "title": "Research",
        "checksum": "b" * 64,
        "metadata": {}
    }

    monkeypatch.setattr(
        pipeline,
        "create_chunks",
        lambda text, chunk_size, overlap: []
    )

    records = pipeline.generate_document_chunks(document)

    assert records == []


def test_generate_document_chunks_invalid_location(monkeypatch):

    document = {
        "doc_id": "a" * 64,
        "text": "Research text",
        "source": "research.txt",
        "file_type": "txt",
        "title": "Research",
        "checksum": "b" * 64,
        "metadata": {}
    }

    monkeypatch.setattr(
        pipeline,
        "create_chunks",
        lambda text, chunk_size, overlap: ["Text not present"]
    )

    with pytest.raises(ValueError, match="Could not locate chunk"):
        pipeline.generate_document_chunks(document)


def test_generate_document_chunks_unique_ids(monkeypatch):

    document = {
        "doc_id": "a" * 64,
        "text": "First part. Second part.",
        "source": "research.txt",
        "file_type": "txt",
        "title": "Research",
        "checksum": "b" * 64,
        "metadata": {}
    }

    monkeypatch.setattr(
        pipeline,
        "create_chunks",
        lambda text, chunk_size, overlap: [
            "First part.",
            "Second part."
        ]
    )

    monkeypatch.setattr(
        pipeline,
        "validate_chunk",
        lambda record: record
    )

    monkeypatch.setattr(
        pipeline,
        "serialize_chunk",
        lambda record: record
    )

    records = pipeline.generate_document_chunks(document)

    chunk_ids = [record["chunk_id"] for record in records]

    assert len(chunk_ids) == len(set(chunk_ids))


# ==================================================
# TEST 3: DOCUMENT METADATA PROCESSING
# ==================================================

def test_process_documents_metadata_success(tmp_path, monkeypatch):

    source_file = tmp_path / "research.txt"
    source_file.write_text("Research content", encoding="utf-8")

    extracted_file = tmp_path / "documents.jsonl"
    cleaned_file = tmp_path / "output" / "cleaned.jsonl"

    extracted_file.write_text(
        '{"title": "Research", "text": "Original text", '
        '"source": "' + str(source_file) + '", "file_type": "txt"}\n',
        encoding="utf-8"
    )

    monkeypatch.setattr(pipeline, "EXTRACTED_FILE", extracted_file)
    monkeypatch.setattr(pipeline, "CLEANED_FILE", cleaned_file)

    monkeypatch.setattr(
        pipeline,
        "clean_document",
        lambda document: (
            {**document, "text": "Cleaned research content"},
            {}
        )
    )

    monkeypatch.setattr(
        pipeline,
        "add_identifiers",
        lambda document: {
            **document,
            "doc_id": "a" * 64,
            "checksum": "b" * 64
        }
    )

    monkeypatch.setattr(
        pipeline,
        "validate_document",
        lambda document: document
    )

    monkeypatch.setattr(
        pipeline,
        "serialize_document",
        lambda document: document
    )

    documents = pipeline.process_documents_metadata()

    assert len(documents) == 1
    assert documents[0]["text"] == "Cleaned research content"
    assert documents[0]["doc_id"] == "a" * 64
    assert documents[0]["checksum"] == "b" * 64

    assert documents[0]["metadata"]["dataset"] == "local_research_documents"
    assert documents[0]["metadata"]["file_name"] == "research.txt"

    assert cleaned_file.exists()

    saved_documents = [
        json.loads(line)
        for line in cleaned_file.read_text(encoding="utf-8").splitlines()
    ]

    assert len(saved_documents) == 1


def test_process_documents_metadata_missing_file(tmp_path, monkeypatch):

    missing_file = tmp_path / "missing.jsonl"

    monkeypatch.setattr(pipeline, "EXTRACTED_FILE", missing_file)

    with pytest.raises(FileNotFoundError):
        pipeline.process_documents_metadata()


def test_process_documents_metadata_skips_empty_text(tmp_path, monkeypatch):

    source_file = tmp_path / "research.txt"
    source_file.write_text("Research", encoding="utf-8")

    extracted_file = tmp_path / "documents.jsonl"
    cleaned_file = tmp_path / "output" / "cleaned.jsonl"

    extracted_file.write_text(
        json.dumps({
            "title": "Empty document",
            "text": "   ",
            "source": str(source_file),
            "file_type": "txt"
        }) + "\n",
        encoding="utf-8"
    )

    monkeypatch.setattr(pipeline, "EXTRACTED_FILE", extracted_file)
    monkeypatch.setattr(pipeline, "CLEANED_FILE", cleaned_file)

    monkeypatch.setattr(
        pipeline,
        "clean_document",
        lambda document: (document, {})
    )

    documents = pipeline.process_documents_metadata()

    assert documents == []
    assert cleaned_file.exists()
    assert cleaned_file.read_text(encoding="utf-8") == ""


# ==================================================
# TEST 4: COMPLETE PIPELINE
# ==================================================

def test_run_pipeline_success(tmp_path, monkeypatch):

    chunk_dir = tmp_path / "chunks"

    output_file = chunk_dir / "local_research_chunks.jsonl"
    report_file = chunk_dir / "pipeline_report.json"

    monkeypatch.setattr(pipeline, "CHUNK_OUTPUT_DIR", chunk_dir)
    monkeypatch.setattr(pipeline, "CHUNK_OUTPUT_FILE", output_file)
    monkeypatch.setattr(pipeline, "REPORT_FILE", report_file)

    document = {
        "doc_id": "a" * 64,
        "title": "Research Paper",
        "text": "Research content",
        "source": "research.txt",
        "file_type": "txt",
        "checksum": "b" * 64,
        "metadata": {}
    }

    monkeypatch.setattr(
        pipeline,
        "process_documents",
        lambda: {
            "total_files": 1,
            "failed_files": 0
        }
    )

    monkeypatch.setattr(
        pipeline,
        "process_documents_metadata",
        lambda: [document]
    )

    monkeypatch.setattr(
        pipeline,
        "validate_document",
        lambda record: record
    )

    monkeypatch.setattr(
        pipeline,
        "serialize_document",
        lambda record: record
    )

    monkeypatch.setattr(
        pipeline,
        "generate_document_chunks",
        lambda record: [{
            "chunk_id": "c" * 64,
            "doc_id": record["doc_id"],
            "chunk_index": 0,
            "text": "Research content",
            "start_char": 0,
            "end_char": 16,
            "metadata": {}
        }]
    )

    report = pipeline.run_pipeline()

    assert report["status"] == "PASSED"
    assert report["input_documents"] == 1
    assert report["processed_documents"] == 1
    assert report["total_chunks"] == 1
    assert report["unique_chunks"] == 1

    assert output_file.exists()
    assert report_file.exists()

    saved_report = json.loads(
        report_file.read_text(encoding="utf-8")
    )

    assert saved_report["status"] == "PASSED"


def test_run_pipeline_with_no_documents(tmp_path, monkeypatch):

    chunk_dir = tmp_path / "chunks"

    monkeypatch.setattr(pipeline, "CHUNK_OUTPUT_DIR", chunk_dir)
    monkeypatch.setattr(
        pipeline,
        "CHUNK_OUTPUT_FILE",
        chunk_dir / "local_research_chunks.jsonl"
    )
    monkeypatch.setattr(
        pipeline,
        "REPORT_FILE",
        chunk_dir / "pipeline_report.json"
    )

    monkeypatch.setattr(
        pipeline,
        "process_documents",
        lambda: {
            "total_files": 0,
            "failed_files": 0
        }
    )

    monkeypatch.setattr(
        pipeline,
        "process_documents_metadata",
        lambda: []
    )

    report = pipeline.run_pipeline()

    assert report["processed_documents"] == 0
    assert report["total_chunks"] == 0
    assert report["status"] == "FAILED"
