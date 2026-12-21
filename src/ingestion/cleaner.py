import json
import re
import unicodedata
from pathlib import Path


def normalize_unicode(text: str) -> str:
    """Normalize Unicode without unnecessarily changing scientific notation."""
    return unicodedata.normalize("NFC", text)


def remove_control_characters(text: str) -> str:
    """Remove unwanted control and zero-width characters."""
    text = text.replace("\ufeff", "").replace("\u200b", "")

    return "".join(
    " " if char.isspace() else char
    for char in text
    if char.isspace()
    or unicodedata.category(char) not in {"Cc", "Cs"}
    )   


def normalize_whitespace(text: str) -> str:
    """Replace repeated whitespace with a single space."""
    return re.sub(r"\s+", " ", text).strip()


def clean_text(text: str) -> str:
    """Apply the complete research-text cleaning process."""
    if text is None:
        return ""

    if not isinstance(text, str):
        raise TypeError("Document text must be a string or None.")

    text = normalize_unicode(text)
    text = remove_control_characters(text)
    text = normalize_whitespace(text)

    return text


def clean_document(document: dict) -> tuple[dict, bool]:
    """Clean document text while preserving its original metadata."""
    if not isinstance(document, dict):
        raise TypeError("Document must be a dictionary.")

    cleaned = document.copy()

    original_text = document.get("text")
    cleaned_text = clean_text(original_text)

    cleaned["text"] = cleaned_text

    changed = cleaned_text != (original_text or "")

    return cleaned, changed


def clean_jsonl(
    input_path: str,
    output_path: str,
    report_path: str
) -> dict:
    """Clean a JSONL dataset and generate a reproducible report."""

    input_file = Path(input_path)
    output_file = Path(output_path)
    report_file = Path(report_path)

    if not input_file.is_file():
        raise FileNotFoundError(f"Input dataset not found: {input_file}")

    output_file.parent.mkdir(parents=True, exist_ok=True)
    report_file.parent.mkdir(parents=True, exist_ok=True)

    total_records = 0
    changed_records = 0
    empty_text_records = 0

    with input_file.open("r", encoding="utf-8") as source, \
         output_file.open("w", encoding="utf-8") as destination:

        for line_number, line in enumerate(source, start=1):
            if not line.strip():
                continue

            try:
                document = json.loads(line)
                cleaned, changed = clean_document(document)
            except (json.JSONDecodeError, TypeError, ValueError) as error:
                raise ValueError(
                    f"Invalid record at line {line_number}: {error}"
                ) from error

            total_records += 1
            changed_records += int(changed)

            if not cleaned["text"]:
                empty_text_records += 1

            destination.write(
                json.dumps(cleaned, ensure_ascii=False) + "\n"
            )

    report = {
        "input_file": str(input_file),
        "output_file": str(output_file),
        "total_records": total_records,
        "changed_records": changed_records,
        "unchanged_records": total_records - changed_records,
        "empty_text_records": empty_text_records,
        "status": "COMPLETED"
    }

    with report_file.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4, ensure_ascii=False)

    return report


if __name__ == "__main__":
    report = clean_jsonl(
        input_path="data/raw/scifact/scifact/corpus.jsonl",
        output_path="data/processed/scifact/cleaned_corpus.jsonl",
        report_path="data/processed/scifact/cleaning_report.json"
    )

    print("\n========== TEXT CLEANING REPORT ==========")

    for key, value in report.items():
        print(f"{key}: {value}")

    print("==========================================")
