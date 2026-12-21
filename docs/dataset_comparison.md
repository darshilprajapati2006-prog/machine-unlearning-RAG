# Dataset Comparison and Feasibility Analysis

## Project
End-to-End Machine Unlearning for Hybrid
Retrieval-Augmented Generative AI Systems

## 1. Evaluation Criteria

Each dataset will be evaluated using:

1. RAG compatibility
2. Hybrid retrieval compatibility
3. Document availability
4. Dataset size
5. Forget and retain experiment suitability
6. Evaluation metrics availability
7. License and usage permissions
8. Reproducibility
9. Computational requirements

## 2. Dataset Comparison

| Dataset | Primary Purpose | Proposed Role |
|---|---|---|
| BEIR SciFact | Scientific retrieval | Primary retrieval benchmark |
| TOFU | LLM unlearning | Optional LLM evaluation |
| MUSE | Unlearning evaluation | Advanced benchmark |
| Natural Questions | Question answering | Optional QA evaluation |
| HotpotQA | Multi-hop QA | Optional reasoning evaluation |

## 3. Technical Feasibility

### BEIR SciFact
- Provides scientific document corpus.
- Includes queries and relevance judgments.
- Suitable for BM25 and dense retrieval experiments.
- Proposed as primary retrieval benchmark.

### TOFU
- Designed for language model unlearning.
- Useful for evaluating forgetting and retention.
- Not a direct RAG index deletion benchmark.

### MUSE
- Provides comprehensive unlearning evaluation.
- Useful for advanced experiments.
- Requires additional implementation and compute.

### Natural Questions
- Large-scale question answering dataset.
- Useful for QA evaluation.
- May require substantial storage and processing.

### HotpotQA
- Multi-document reasoning benchmark.
- Useful for testing retrieval across documents.
- Optional for the initial implementation.

## 4. Preliminary Decision

Primary retrieval benchmark:
BEIR SciFact.

Additional research:
TOFU and MUSE.

Optional QA benchmarks:
Natural Questions and HotpotQA.

## 5. Pending Verification

- Exact dataset versions.
- Official source and download method.
- Dataset license and redistribution permissions.
- Storage and compute requirements.
- Compatibility with our ingestion pipeline.
- Final forget/retain partition strategy.

## 6. Final Approval

Status: PENDING

No dataset has been approved for collection yet.

Final selection will be made after technical
and licensing verification.
