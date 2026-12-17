import argparse
import csv
import random
from pathlib import Path

from .crawler import discover, write_urls
from .downloader import download_all
from .classical_scraper import scrape_all
from .corpus import build_corpora
from .retrieval import bm25_search, dense_search
from .evaluation import precision_at_5, ndcg_at_10


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def sample_50(urls_csv: Path, output_csv: Path, seed: int = 2026) -> list[str]:
    with urls_csv.open("r", encoding="utf-8", newline="") as handle:
        rows = sorted(csv.DictReader(handle), key=lambda row: row["doc_id"])
    selected = random.Random(seed).sample(rows, min(50, len(rows)))
    with output_csv.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["doc_id", "source_url"])
        writer.writeheader()
        writer.writerows({key: row[key] for key in ("doc_id", "source_url")} for row in selected)
    return [row["doc_id"] for row in selected]


def run_pipeline() -> None:
    urls_csv = DATA / "urls.csv"
    raw_dir = DATA / "raw" / "books"
    log_csv = DATA / "crawl_log.csv"
    classical_csv = DATA / "processed" / "books_classical.csv"

    rows = discover()
    write_urls(rows, urls_csv)
    download_all(urls_csv, raw_dir, log_csv)
    scrape_all(urls_csv, raw_dir, classical_csv)

    sample_csv = DATA / "gold_standard" / "sample_50.csv"
    sample_csv.parent.mkdir(parents=True, exist_ok=True)
    sample_ids = set(sample_50(urls_csv, sample_csv))
    build_corpora(raw_dir, classical_csv, DATA / "processed")
    build_corpora(raw_dir, classical_csv, DATA / "processed", sample_ids)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["crawl", "retrieve"])
    args = parser.parse_args()
    if args.command == "crawl":
        run_pipeline()
    else:
        corpus = DATA / "processed" / "B.csv"
        queries = DATA / "queries.csv"
        qrels = DATA / "gold_standard" / "qrels_50.csv"
        if not queries.exists() or not qrels.exists():
            raise SystemExit("Create data/queries.csv and data/gold_standard/qrels_50.csv first")
        rankings = DATA / "processed" / "ranking_bm25.csv"
        bm25_search(corpus, queries, rankings)
        print("P@5:", precision_at_5(rankings, qrels))
        print("NDCG@10:", ndcg_at_10(rankings, qrels))


if __name__ == "__main__":
    main()
