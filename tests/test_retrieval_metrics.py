from src.evaluation import ndcg_at_10, precision_at_5
from pathlib import Path
import tempfile
import csv


def test_precision_and_ndcg_manual_example():
    with tempfile.TemporaryDirectory() as directory:
        directory = Path(directory)
        ranking = directory / "ranking.csv"
        qrels = directory / "qrels.csv"
        with ranking.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=["query_id", "doc_id", "rank", "score", "corpus", "model"])
            writer.writeheader()
            writer.writerows([
                {"query_id": "q1", "doc_id": "d1", "rank": 1, "score": 1, "corpus": "B", "model": "BM25"},
                {"query_id": "q1", "doc_id": "d2", "rank": 2, "score": 0.5, "corpus": "B", "model": "BM25"},
            ])
        with qrels.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=["query_id", "doc_id", "relevance"])
            writer.writeheader()
            writer.writerows([
                {"query_id": "q1", "doc_id": "d1", "relevance": 2},
                {"query_id": "q1", "doc_id": "d2", "relevance": 0},
            ])
        assert precision_at_5(ranking, qrels)["q1"] == 0.2
        assert round(ndcg_at_10(ranking, qrels)["q1"], 6) == 1.0
