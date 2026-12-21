
# Phase 1 — Reproducibility Guide

## 1. Purpose

This document describes the environment, configuration, dataset outputs, and validation artifacts used to reproduce the Phase 1 data ingestion and preprocessing workflow.

## 2. Environment

Recorded environment from `validation/reproducibility_report.json`:

| Component | Recorded value |
|---|---|
| Python | 3.13.7 |
| Implementation | CPython |
| Operating System | macOS 27.3 |
| Architecture | arm64 |
| Recorded installed packages | 89 |

The package versions are recorded in:

`validation/reproducibility_report.json`

## 3. Installation

### Clone the repository

```bash
git clone <repository-url>
cd machine-unlearning-RAG
```

### Create and activate the virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 4. Dataset Organization

Raw input directories:

```text
data/raw/
├── pdf/
├── txt/
└── scifact/
```

Processed output directories:

```text
data/processed/
├── extracted/
├── scifact/
└── chunks/
```

Validation artifacts:

```text
validation/
├── data_validation_report.json
├── reproducibility_report.json
├── unit_test_report.json
└── pytest_results.json
```

## 5. Processing Configuration

Configuration file:

`configs/ingestion_config.yaml`

| Configuration | Value |
|---|---|
| Supported formats | PDF, TXT |
| Text encoding | UTF-8 |
| Document ID algorithm | SHA-256 |
| Checksum algorithm | SHA-256 |
| Chunk size | 1,000 characters |
| Chunk overlap | 150 characters |
| Timestamp timezone | UTC |
| Deterministic document IDs | True |
| Deterministic chunking | True |
| Preserve input order | True |
| Random seed | 42 |

## 6. Reproducibility Principles

### 6.1 Stable Document Identification

SHA-256 is used for document identification and content checksums.

### 6.2 Deterministic Chunk Identification

Chunk identifiers are generated from the document identifier, chunk index, and chunk text using SHA-256.

### 6.3 Consistent Chunking

The chunking configuration uses a fixed chunk size and overlap.

The SciFact chunker uses sentence-aware splitting and word-based splitting for sentences exceeding the configured chunk size.

### 6.4 Input Order

The configuration specifies preservation of input order to support consistent processing.

## 7. Run Tests

Activate the virtual environment and run:

```bash
python -m pytest -v
```

Generate a JSON test report:

```bash
python -m pytest -v \
  --json-report \
  --json-report-file=validation/pytest_results.json
```

## 8. Validation Reports

Review the following files after processing:

```text
validation/data_validation_report.json
validation/reproducibility_report.json
validation/unit_test_report.json
validation/pytest_results.json
```

Pipeline reports:

```text
data/processed/extracted/ingestion_report.json
data/processed/chunks/pipeline_report.json
data/processed/chunks/chunking_report.json
```

## 9. Reproducibility Considerations

For consistent results:

1. Use the same input dataset version.
2. Preserve the raw dataset files.
3. Use the same processing configuration.
4. Maintain the same document and chunk identification algorithms.
5. Keep dependency versions consistent.
6. Compare generated validation reports after execution.

The recorded environment is macOS arm64. Results on other platforms may vary depending on dependency versions and processing implementations.

## 10. Current Limitations

- The SciFact dataset source manifest still has unverified license and version fields.
- The project configuration currently references `data/processed/validation/` for some reports, whereas the recorded validation reports are stored in the root `validation/` directory. These paths should be aligned before claiming a fully reproducible clean setup.
- A complete end-to-end RAG and machine unlearning workflow is outside the current Phase 1 implementation.
