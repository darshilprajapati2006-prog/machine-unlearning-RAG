
# Phase 1 — Validation and Testing Report

## 1. Objective

This document records the validation and testing results for the Phase 1 ingestion and preprocessing components.

The results are based on the generated validation reports and recorded pytest execution.

## 2. Dataset Validation

Report file:

`validation/data_validation_report.json`

Recorded summary:

| Metric | Result |
|---|---:|
| Files checked | 5 |
| Existing files | 5 |
| Total records | 21,075 |
| Failed checks | 0 |
| Overall status | PASSED |

### 2.1 SciFact Cleaned Corpus

| Metric | Result |
|---|---:|
| Records | 5,183 |
| Invalid JSONL lines | 0 |
| Invalid required-field records | 0 |
| Empty or invalid text records | 0 |
| Invalid metadata records | 0 |

### 2.2 SciFact Identified Corpus

| Metric | Result |
|---|---:|
| Records | 5,183 |
| Unique document IDs | 5,183 |
| Missing IDs | 0 |
| Duplicate IDs | 0 |
| Invalid SHA-256 fields | 0 |

### 2.3 SciFact Chunks

| Metric | Result |
|---|---:|
| Total chunks | 10,627 |
| Unique chunk IDs | 10,627 |
| Duplicate chunk IDs | 0 |
| Invalid chunk positions | 0 |
| Missing document references | 0 |
| Invalid SHA-256 fields | 0 |

### 2.4 Local Research Documents

| Metric | Result |
|---|---:|
| Extracted documents | 2 |
| Local research chunks | 80 |
| Unique document IDs | 2 |
| Unique chunk IDs | 80 |
| Invalid records | 0 |
| Missing document references | 0 |

## 3. Ingestion Validation

Report file:

`data/processed/extracted/ingestion_report.json`

| Metric | Result |
|---|---:|
| Total input files | 2 |
| Processed files | 2 |
| PDF documents | 1 |
| TXT documents | 1 |
| Failed files | 0 |
| Duplicate document IDs | 0 |
| Status | PASSED |

## 4. Chunking Validation

### SciFact

Report file:

`data/processed/chunks/chunking_report.json`

| Metric | Result |
|---|---:|
| Input documents | 5,183 |
| Processed documents | 5,183 |
| Invalid documents | 0 |
| Total chunks | 10,627 |
| Unique chunks | 10,627 |
| Duplicate chunks | 0 |
| Average chunks per document | 2.05 |
| Status | PASSED |

### Local Research Documents

Report file:

`data/processed/chunks/pipeline_report.json`

| Metric | Result |
|---|---:|
| Input documents | 2 |
| Processed documents | 2 |
| Total chunks | 80 |
| Unique chunks | 80 |
| Schema validation | PASSED |
| Errors | 0 |
| Status | PASSED |

## 5. Unit Testing

Recorded unit test report:

`validation/unit_test_report.json`

| Metric | Result |
|---|---:|
| Test framework | pytest |
| Total tests | 129 |
| Passed | 129 |
| Failed | 0 |
| Skipped | 0 |
| Recorded status | PASSED |

A subsequent pytest execution was also recorded in the project terminal:

- 153 tests passed.
- 0 failures.
- Execution time: 0.29 seconds.

The two results represent separate test executions. They should not be added together.

## 6. Reproducibility Validation

The reproducibility report records:

- Python version: 3.13.7
- Python implementation: CPython
- Operating system: macOS 27.3
- Architecture: arm64
- Document ID algorithm: SHA-256
- Checksum algorithm: SHA-256
- Chunk size: 1,000 characters
- Chunk overlap: 150 characters
- Deterministic IDs: Enabled
- Deterministic chunking: Enabled
- Input order preservation: Enabled
- Random seed: 42

## 7. Overall Result

The recorded Phase 1 data validation report has a PASSED status, with five checked files, 21,075 total records, and zero failed checks.

The local ingestion and chunking reports also show PASSED status.

The recorded unit-test report shows 129 passed tests and zero failures. A separate subsequent pytest run showed 153 passed tests.

## 8. Report Locations

- `validation/data_validation_report.json`
- `validation/reproducibility_report.json`
- `validation/unit_test_report.json`
- `validation/pytest_results.json`
- `data/processed/extracted/ingestion_report.json`
- `data/processed/chunks/pipeline_report.json`
- `data/processed/chunks/chunking_report.json`
