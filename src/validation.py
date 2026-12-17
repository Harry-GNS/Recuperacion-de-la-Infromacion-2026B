from __future__ import annotations

import csv
from pathlib import Path


FIELDS = [
    "book_id", "title", "category", "description", "price", "currency",
    "rating", "available_stock", "number_of_reviews", "image_url",
]


def normalize(value: str | None) -> str | None:
    if value is None:
        return None
    value = " ".join(value.strip().split())
    return value or None


def compare_extraction(gold_csv: Path, extraction_csv: Path) -> dict[str, object]:
    with gold_csv.open("r", encoding="utf-8", newline="") as handle:
        gold = {row["doc_id"]: row for row in csv.DictReader(handle)}
    with extraction_csv.open("r", encoding="utf-8", newline="") as handle:
        extracted = {row["doc_id"]: row for row in csv.DictReader(handle)}

    report: dict[str, object] = {}
    all_correct = 0
    all_evaluated = 0
    for field in FIELDS:
        correct = omissions = errors = invented = 0
        evaluated = 0
        present = 0
        for doc_id, gold_row in gold.items():
            gold_value = normalize(gold_row.get(field))
            extracted_row = extracted.get(doc_id, {})
            extracted_value = normalize(extracted_row.get(field))
            evaluated += 1
            if gold_value is not None:
                present += 1
            if gold_value == extracted_value:
                correct += 1
            elif gold_value is not None and extracted_value is None:
                omissions += 1
            elif gold_value is None and extracted_value is not None:
                invented += 1
            else:
                errors += 1
        all_correct += correct
        all_evaluated += evaluated
        report[field] = {
            "accuracy": correct / evaluated if evaluated else 0.0,
            "present_accuracy": sum(
                normalize(gold_row.get(field)) == normalize(extracted.get(doc_id, {}).get(field))
                for doc_id, gold_row in gold.items()
                if normalize(gold_row.get(field)) is not None
            ) / present if present else 0.0,
            "omissions": omissions,
            "errors": errors,
            "invented": invented,
        }
    report["_global"] = {
        "accuracy": all_correct / all_evaluated if all_evaluated else 0.0,
        "evaluated": all_evaluated,
    }
    return report
