
# End-to-End Machine Unlearning for Hybrid Retrieval-Augmented Generative AI Systems

A research project focused on building an end-to-end machine unlearning framework for hybrid Retrieval-Augmented Generation (RAG) systems.

## Project Overview

The project aims to investigate how information can be selectively removed from a RAG system while preserving the utility of retained information.

The initial phase establishes a reproducible document ingestion and preprocessing foundation. It supports research-document extraction, text cleaning, stable document identification, chunk generation, metadata preservation, and data validation.

## Current Implementation: Phase 1

The following components are implemented:

- PDF and TXT document ingestion.
- JSONL loading for structured datasets.
- Unicode normalization and text cleaning.
- SHA-256-based document identifiers and checksums.
- Sentence-aware text chunking with configurable overlap.
- Deterministic chunk identifiers.
- Document and chunk schema validation.
- Dataset validation and execution reports.
- Unit tests for ingestion and preprocessing components.

## Dataset Information

### BEIR SciFact

Used as the scientific retrieval corpus.

- Cleaned documents: 5,183
- Identified documents: 5,183
- Generated chunks: 10,627
- Duplicate document IDs: 0
- Duplicate chunk IDs: 0

### Local Research Documents

Used to validate the PDF/TXT ingestion workflow.

- PDF documents processed: 1
- TXT documents processed: 1
- Total documents processed: 2
- Generated chunks: 80
- Failed files: 0

Dataset source and license verification details are maintained in `data/manifests/dataset_sources.csv`. License and version fields that are marked `VERIFY` are not yet confirmed.

## Phase 1 Architecture

```text
                 INPUT DATA
                      |
          +-----------+-----------+
          |                       |
     Local PDF/TXT            BEIR SciFact
          |                       |
     Document Loader         JSONL Loader
          |                       |
     Text Extraction         Text Cleaning
          |                       |
     Text Cleaning           Document IDs
          |                       |
     Document IDs            SHA-256 Checksums
          |                       |
     Chunk Generation        Sentence-aware
          |                  Chunk Generation
          |                       |
          +-----------+-----------+
                      |
             Schema Validation
                      |
             Data Validation
                      |
              JSONL Outputs
                      |
          Validation and Reports
```

For the detailed architecture and processing flow, see [`docs/phase1_architecture.md`](docs/phase1_architecture.md).

## Validation Summary

Recorded Phase 1 validation results:

| Validation | Result |
|---|---:|
| Files checked | 5 |
| Total records checked | 21,075 |
| Failed data checks | 0 |
| SciFact documents | 5,183 |
| SciFact chunks | 10,627 |
| Local research chunks | 80 |
| Recorded unit-test report | 129 passed, 0 failed |

A subsequent pytest execution also reported 153 passed tests. See [`docs/phase1_validation_report.md`](docs/phase1_validation_report.md) for the distinction between these test runs.

## Project Structure

```text
machine-unlearning-RAG/
│
├── configs/
│   └── ingestion_config.yaml
│
├── data/
│   ├── raw/
│   │   ├── pdf/
│   │   ├── txt/
│   │   └── scifact/
│   ├── manifests/
│   └── processed/
│       ├── extracted/
│       ├── scifact/
│       └── chunks/
│
├── docs/
│   ├── dataset_card.md
│   ├── dataset_research.md
│   ├── dataset_comparison.md
│   ├── dataset_verification.md
│   ├── phase1_architecture.md
│   ├── phase1_validation_report.md
│   └── phase1_reproducibility.md
│
├── src/
│   ├── ingestion/
│   ├── validation/
│   ├── retrieval/
│   ├── embeddings/
│   ├── generation/
│   └── unlearning/
│
├── tests/
├── validation/
├── requirements.txt
└── README.md
```

## Environment Setup

### 1. Clone the repository

```bash
git clone <repository-url>
cd machine-unlearning-RAG
```

### 2. Create a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Run the test suite

```bash
python -m pytest -v
```

To generate a JSON test report:

```bash
python -m pytest -v \
  --json-report \
  --json-report-file=validation/pytest_results.json
```

**Note:** The ingestion modules contain the processing implementation. Refer to the module entry points and configuration before executing individual pipeline stages.

## Reproducibility

The current configuration specifies:

- Document ID algorithm: SHA-256
- Checksum algorithm: SHA-256
- Chunk size: 1,000 characters
- Chunk overlap: 150 characters
- Deterministic document IDs: Enabled
- Deterministic chunking: Enabled
- Input order preservation: Enabled
- Random seed: 42

See [`docs/phase1_reproducibility.md`](docs/phase1_reproducibility.md).

## Project Roadmap

| Phase | Component | Status |
|---|---|---|
| Phase 1 | Data ingestion and preprocessing | Implemented |
| Phase 2 | Embedding generation | Planned |
| Phase 3 | Hybrid retrieval system | Planned |
| Phase 4 | RAG generation pipeline | Planned |
| Phase 5 | Machine unlearning mechanisms | Planned |
| Phase 6 | Evaluation and comparative analysis | Planned |

## Research Objective

The long-term objective is to develop and evaluate machine unlearning techniques for hybrid RAG systems, measuring whether targeted information can be removed while maintaining retrieval and generation quality for retained information.

---

**Project:** End-to-End Machine Unlearning for Hybrid Retrieval-Augmented Generative AI Systems
