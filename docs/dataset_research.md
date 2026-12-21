# Dataset Research and Selection

## Project
End-to-End Machine Unlearning for Hybrid
Retrieval-Augmented Generative AI Systems

## 1. Objective
Select suitable datasets for:
- Hybrid information retrieval
- PDF and TXT ingestion
- Document-level machine unlearning
- Retrieval and unlearning evaluation

## 2. Candidate Datasets

### BEIR
Purpose: Information retrieval benchmarking.
Repository: https://github.com/beir-cellar/beir

### SciFact
Purpose: Scientific document retrieval.
Corpus: 5,183 documents (BEIR version).
Queries: 1,109.
Source: https://github.com/allenai/scifact

### TOFU
Purpose: Language model unlearning evaluation.
Source: https://huggingface.co/datasets/locuslab/TOFU

### Natural Questions
Purpose: Open-domain question answering.
Source: https://ai.google.com/research/NaturalQuestions/download

### HotpotQA
Purpose: Multi-hop question answering.
Source: https://github.com/hotpotqa/hotpot

### MUSE
Purpose: Comprehensive LLM unlearning evaluation.
Source: https://muse-bench.github.io/

## 3. Proposed Dataset Architecture

Primary retrieval corpus:
BEIR SciFact.

PDF ingestion:
Curated openly licensed research papers.

TXT ingestion:
Scientific abstracts and text documents.

Forget set:
Selected document IDs from the master corpus.

Retain set:
Remaining document IDs.

Optional LLM unlearning evaluation:
TOFU and MUSE.

## 4. Selection Criteria
- Relevance to RAG
- Compatibility with hybrid retrieval
- Dataset size
- Document availability
- Evaluation quality
- Licensing and usage permissions
- Reproducibility
- Suitability for deletion experiments

## 5. Important Design Requirements
- Stable document identifiers
- Unique chunk identifiers
- SHA-256 checksums
- Reproducible forget/retain splits
- Source and license tracking
- Retrieval evaluation before and after deletion

## 6. Current Decision

Proposed primary retrieval benchmark:
BEIR SciFact.

Final corpus approval:
Pending license and source verification.

Dataset collection:
Not started.

## 7. References
- BEIR: https://github.com/beir-cellar/beir
- SciFact: https://github.com/allenai/scifact
- TOFU: https://huggingface.co/datasets/locuslab/TOFU
- MUSE: https://muse-bench.github.io/
- Natural Questions: https://ai.google.com/research/NaturalQuestions/download
- HotpotQA: https://github.com/hotpotqa/hotpot
