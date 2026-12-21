
import csv
import json
from pathlib import Path


def validate_jsonl(file_path, required_fields):
    """
    Validate JSONL records for:
    - Valid JSON
    - Required fields
    - Empty values
    - Duplicate IDs
    - Invalid data types
    """

    file_path = Path(file_path)

    result = {
        "file": str(file_path),
        "total_records": 0,
        "valid_records": 0,
        "invalid_records": 0,
        "duplicate_ids": [],
        "errors": [],
        "ids": set()
    }

    if not file_path.exists():
        result["errors"].append(f"File not found: {file_path}")
        result["invalid_records"] = 1
        return result

    with file_path.open("r", encoding="utf-8") as file:

        for line_number, line in enumerate(file, start=1):

            if not line.strip():
                result["errors"].append(
                    f"Line {line_number}: Empty line"
                )
                result["invalid_records"] += 1
                continue

            result["total_records"] += 1

            try:
                record = json.loads(line)
            except json.JSONDecodeError as error:
                result["errors"].append(
                    f"Line {line_number}: Invalid JSON - {error}"
                )
                result["invalid_records"] += 1
                continue

            if not isinstance(record, dict):
                result["errors"].append(
                    f"Line {line_number}: Record must be a dictionary"
                )
                result["invalid_records"] += 1
                continue

            record_errors = []

            # Check required fields
            for field in required_fields:
                if field not in record:
                    record_errors.append(
                        f"Missing required field: {field}"
                    )

                elif record[field] is None:
                    record_errors.append(
                        f"Null value in field: {field}"
                    )

                elif isinstance(record[field], str) and not record[field].strip():
                    record_errors.append(
                        f"Empty value in field: {field}"
                    )

            # Validate ID
            record_id = record.get("_id")

            if not isinstance(record_id, str) or not record_id.strip():
                record_errors.append("Invalid or missing _id")

            else:
                if record_id in result["ids"]:
                    result["duplicate_ids"].append(record_id)
                    record_errors.append(
                        f"Duplicate ID: {record_id}"
                    )
                else:
                    result["ids"].add(record_id)

            # Validate text
            if "text" in record and not isinstance(record["text"], str):
                record_errors.append("Text must be a string")

            # Validate title when present
            if "title" in record and not isinstance(record["title"], str):
                record_errors.append("Title must be a string")

            # Validate metadata when present
            if "metadata" in record and not isinstance(record["metadata"], dict):
                record_errors.append("Metadata must be a dictionary")

            if record_errors:
                result["invalid_records"] += 1

                for error in record_errors:
                    result["errors"].append(
                        f"Line {line_number}: {error}"
                    )
            else:
                result["valid_records"] += 1

    return result


def validate_qrels(file_path, query_ids, corpus_ids):
    """
    Validate relevance judgment TSV files.
    """

    file_path = Path(file_path)

    result = {
        "file": str(file_path),
        "total_records": 0,
        "valid_records": 0,
        "invalid_records": 0,
        "duplicate_pairs": [],
        "errors": []
    }

    if not file_path.exists():
        result["errors"].append(f"File not found: {file_path}")
        result["invalid_records"] = 1
        return result

    seen_pairs = set()

    with file_path.open("r", encoding="utf-8", newline="") as file:

        reader = csv.DictReader(file, delimiter="\t")

        required_columns = {
            "query-id",
            "corpus-id",
            "score"
        }

        if not required_columns.issubset(reader.fieldnames or []):
            result["errors"].append(
                "Missing required TSV columns"
            )
            result["invalid_records"] = 1
            return result

        for row_number, row in enumerate(reader, start=2):

            result["total_records"] += 1
            row_errors = []

            query_id = row.get("query-id")
            corpus_id = row.get("corpus-id")
            score = row.get("score")

            if not query_id or not query_id.strip():
                row_errors.append("Missing query ID")
            elif query_id not in query_ids:
                row_errors.append(
                    f"Unknown query ID: {query_id}"
                )

            if not corpus_id or not corpus_id.strip():
                row_errors.append("Missing corpus ID")
            elif corpus_id not in corpus_ids:
                row_errors.append(
                    f"Unknown corpus ID: {corpus_id}"
                )

            try:
                relevance_score = int(score)
                if relevance_score < 0:
                    row_errors.append("Negative relevance score")
            except (ValueError, TypeError):
                row_errors.append("Invalid relevance score")

            if query_id and corpus_id:
                pair = (query_id, corpus_id)

                if pair in seen_pairs:
                    result["duplicate_pairs"].append(pair)
                    row_errors.append(
                        f"Duplicate query-corpus pair: {pair}"
                    )
                else:
                    seen_pairs.add(pair)

            if row_errors:
                result["invalid_records"] += 1

                for error in row_errors:
                    result["errors"].append(
                        f"Row {row_number}: {error}"
                    )
            else:
                result["valid_records"] += 1

    return result


def validate_scifact(
    data_dir="data/raw/scifact/scifact"
):
    """
    Run complete SciFact dataset validation.
    """

    data_dir = Path(data_dir)

    corpus_result = validate_jsonl(
        data_dir / "corpus.jsonl",
        required_fields=["_id", "title", "text"]
    )

    query_result = validate_jsonl(
        data_dir / "queries.jsonl",
        required_fields=["_id", "text"]
    )

    corpus_ids = corpus_result["ids"]
    query_ids = query_result["ids"]

    train_result = validate_qrels(
        data_dir / "qrels/train.tsv",
        query_ids,
        corpus_ids
    )

    test_result = validate_qrels(
        data_dir / "qrels/test.tsv",
        query_ids,
        corpus_ids
    )

    results = {
        "dataset": "BEIR SciFact",
        "corpus": corpus_result,
        "queries": query_result,
        "train_qrels": train_result,
        "test_qrels": test_result
    }

    # Remove internal ID sets before saving JSON report
    for section in results.values():
        if isinstance(section, dict):
            section.pop("ids", None)

    return results


def save_validation_report(results):
    """
    Save validation results as a JSON report.
    """

    output_dir = Path("data/processed")
    output_dir.mkdir(parents=True, exist_ok=True)

    output_file = output_dir / "validation_report.json"

    with output_file.open("w", encoding="utf-8") as file:
        json.dump(results, file, indent=4, ensure_ascii=False)

    print(f"\nValidation report saved: {output_file}")


def print_validation_report(results):
    """
    Display validation summary.
    """

    print("\n" + "=" * 55)
    print("       SCIFACT DATASET VALIDATION REPORT")
    print("=" * 55)

    overall_valid = True

    for name, result in results.items():

        if not isinstance(result, dict) or "total_records" not in result:
            continue

        print(f"\n{name.upper()}")

        print(f"Total records   : {result['total_records']}")
        print(f"Valid records   : {result['valid_records']}")
        print(f"Invalid records : {result['invalid_records']}")

        if result["errors"]:
            overall_valid = False

        if result.get("duplicate_ids") or result.get("duplicate_pairs"):
            overall_valid = False

        print("Status          : " + (
            "PASSED" if result["invalid_records"] == 0
            and not result.get("duplicate_ids")
            and not result.get("duplicate_pairs")
            else "FAILED"
        ))

        for error in result["errors"][:10]:
            print("  ERROR:", error)

        if len(result["errors"]) > 10:
            print(f"  ... and {len(result['errors']) - 10} more errors")

    print("\n" + "=" * 55)
    print(
        "OVERALL STATUS:",
        "PASSED" if overall_valid else "FAILED"
    )
    print("=" * 55)


if __name__ == "__main__":

    results = validate_scifact()

    print_validation_report(results)

    save_validation_report(results)
