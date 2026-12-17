from __future__ import annotations

import csv
import math
from pathlib import Path


def precision_at_5(ranking_csv: Path, qrels_csv: Path) -> dict[str, float]:
    with ranking_csv.open("r", encoding="utf-8", newline="") as handle:
        ranking = list(csv.DictReader(handle))
    with qrels_csv.open("r", encoding="utf-8", newline="") as handle:
        qrels = {(row["query_id"], row["doc_id"]): int(row["relevance"]) for row in csv.DictReader(handle)}

    query_ids = sorted(set(row["query_id"] for row in ranking))
    values: dict[str, float] = {}
    for query_id in query_ids:
        top = [row for row in ranking if row["query_id"] == query_id and int(row["rank"]) <= 5]
        relevant = sum(qrels.get((query_id, row["doc_id"]), 0) >= 1 for row in top)
        values[query_id] = relevant / 5 if top else 0.0
    values["_macro"] = sum(values.values()) / len(values) if values else 0.0
    return values


def ndcg_at_10(ranking_csv: Path, qrels_csv: Path) -> dict[str, float]:
    with ranking_csv.open("r", encoding="utf-8", newline="") as handle:
        ranking = list(csv.DictReader(handle))
    with qrels_csv.open("r", encoding="utf-8", newline="") as handle:
        qrels = {(row["query_id"], row["doc_id"]): int(row["relevance"]) for row in csv.DictReader(handle)}

    query_ids = sorted(set(row["query_id"] for row in ranking))
    values: dict[str, float] = {}
    for query_id in query_ids:
        retrieved = sorted(
            (row for row in ranking if row["query_id"] == query_id),
            key=lambda row: int(row["rank"]),
        )[:10]
        dcg = sum(
            (2 ** qrels.get((query_id, row["doc_id"]), 0) - 1) / math.log2(int(row["rank"]) + 1)
            for row in retrieved
        )
        ideal = sorted(
            (qrels.get((query_id, row["doc_id"]), 0) for row in retrieved),
            reverse=True,
        )
        all_rels = [relevance for (qid, _), relevance in qrels.items() if qid == query_id]
        ideal = sorted(all_rels, reverse=True)[:10]
        idcg = sum((2 ** relevance - 1) / math.log2(rank + 1) for rank, relevance in enumerate(ideal, start=1))
        values[query_id] = dcg / idcg if idcg else 0.0
    values["_macro"] = sum(values.values()) / len(values) if values else 0.0
    return values
