# Official Dataset Verification Report

## Project
End-to-End Machine Unlearning for Hybrid RAG Systems

## 1. BEIR SciFact

Source:
https://github.com/beir-cellar/beir

Dataset:
SciFact

Verified:
- 5,183 corpus documents.
- 300 test queries in BEIR.
- Relevance judgments available.
- Supports retrieval evaluation.
- Suitable for BM25 and dense retrieval experiments.

License:
Verify corpus and annotation licenses separately.

Decision:
PRIMARY RETRIEVAL DATASET

## 2. TOFU

Source:
https://huggingface.co/datasets/locuslab/TOFU

Verified:
- 200 fictitious authors.
- Question-answer format.
- Predefined forget sets.
- Predefined retain sets.
- MIT dataset license.

Decision:
ADDITIONAL LLM UNLEARNING BENCHMARK

## 3. MUSE

Source:
https://muse-bench.github.io/

Verified:
- Six unlearning evaluation dimensions.
- Evaluates forgetting and retained utility.
- Designed for language models.

Decision:
OPTIONAL ADVANCED BENCHMARK

## 4. Natural Questions

Source:
https://ai.google.com/research/NaturalQuestions/download

Verified:
- 307K training examples.
- Full dataset approximately 42 GB.
- Simplified training data approximately 4 GB.
- CC BY-SA 3.0.

Decision:
NOT REQUIRED FOR INITIAL IMPLEMENTATION

## 5. HotpotQA

Source:
https://github.com/hotpotqa/hotpot

Verified:
- Approximately 113K question-answer pairs.
- Multi-document reasoning.
- Download approximately 1.27 GB.

Decision:
OPTIONAL FUTURE EVALUATION

## 6. Final Proposed Architecture

Primary retrieval corpus:
BEIR SciFact.

LLM unlearning benchmark:
TOFU.

Advanced evaluation:
MUSE (optional).

PDF ingestion:
Curated research documents with verified licenses.

RAG forgetting:
Controlled document-level forget and retain partitions.

## 7. Remaining Checks

- Pin exact dataset versions.
- Verify component-level licenses.
- Verify source checksums.
- Decide corpus partition strategy.
- Record experiment random seeds.
- Confirm storage requirements.

## 8. Approval Status

Status: PROPOSED

Dataset collection: NOT STARTED

Final approval: PENDING
