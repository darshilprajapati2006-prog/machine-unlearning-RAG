import json
import csv
from pathlib import Path


def load_jsonl(file_path):
    """
    Load a JSONL file into a list of dictionaries.
    """
    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    records = []

    with file_path.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            if not line.strip():
                continue

            try:
                records.append(json.loads(line))
            except json.JSONDecodeError as error:
                raise ValueError(
                    f"Invalid JSON at line {line_number}"
                ) from error

    return records


def load_qrels(file_path):
    """
    Load BEIR relevance judgments from a TSV file.
    """
    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    qrels = []

    with file_path.open("r", encoding="utf-8") as file:
        reader = csv.DictReader(file, delimiter="\t")

        required_columns = {"query-id", "corpus-id", "score"}

        if not required_columns.issubset(reader.fieldnames or []):
            raise ValueError("Invalid qrels TSV column names.")

        for row in reader:
            qrels.append({
                "query_id": str(row["query-id"]),
                "corpus_id": str(row["corpus-id"]),
                "score": int(row["score"])
            })

    return qrels


def load_scifact(data_dir="data/raw/scifact/scifact"):
    """
    Load the complete SciFact dataset.
    """
    data_dir = Path(data_dir)

    corpus = load_jsonl(data_dir / "corpus.jsonl")
    queries = load_jsonl(data_dir / "queries.jsonl")
    train_qrels = load_qrels(data_dir / "qrels/train.tsv")
    test_qrels = load_qrels(data_dir / "qrels/test.tsv")

    return {
        "corpus": corpus,
        "queries": queries,
        "train_qrels": train_qrels,
        "test_qrels": test_qrels
    }
