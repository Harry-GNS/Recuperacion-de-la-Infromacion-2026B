from __future__ import annotations

import csv
import math
import re
from collections import Counter
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def bm25_search(corpus_csv: Path, queries_csv: Path, output_csv: Path, k1: float = 1.5, b: float = 0.75) -> list[dict[str, object]]:
    with corpus_csv.open("r", encoding="utf-8", newline="") as handle:
        documents = list(csv.DictReader(handle))
    with queries_csv.open("r", encoding="utf-8", newline="") as handle:
        queries = list(csv.DictReader(handle))

    tokenized = [tokenize(row["text"]) for row in documents]
    lengths = [len(tokens) for tokens in tokenized]
    average_length = sum(lengths) / len(lengths) if lengths else 1.0
    dfs: Counter[str] = Counter()
    for tokens in tokenized:
        dfs.update(set(tokens))

    results: list[dict[str, object]] = []
    for query in queries:
        query_terms = tokenize(query["query"])
        scores: list[tuple[str, float]] = []
        for row, tokens, length in zip(documents, tokenized, lengths):
            frequencies = Counter(tokens)
            score = 0.0
            for term in set(query_terms):
                frequency = frequencies.get(term, 0)
                if not frequency:
                    continue
                df = dfs.get(term, 0)
                idf = math.log(1 + (len(documents) - df + 0.5) / (df + 0.5))
                denominator = frequency + k1 * (1 - b + b * length / average_length)
                score += idf * frequency * (k1 + 1) / denominator
            scores.append((row["doc_id"], score))
        scores.sort(key=lambda item: (-item[1], item[0]))
        for rank, (doc_id, score) in enumerate(scores[:10], start=1):
            results.append({"query_id": query["query_id"], "doc_id": doc_id, "rank": rank,
                            "score": round(score, 8), "corpus": corpus_csv.stem, "model": "BM25"})

    output_csv.parent.mkdir(parents=True, exist_ok=True)
    fields = ["query_id", "doc_id", "rank", "score", "corpus", "model"]
    with output_csv.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(results)
    return results


def dense_search(corpus_csv: Path, queries_csv: Path, output_csv: Path) -> list[dict[str, object]]:
    with corpus_csv.open("r", encoding="utf-8", newline="") as handle:
        documents = list(csv.DictReader(handle))
    with queries_csv.open("r", encoding="utf-8", newline="") as handle:
        queries = list(csv.DictReader(handle))
    texts = [row["text"] for row in documents]
    vectorizer = TfidfVectorizer(lowercase=True, max_features=5000)
    document_matrix = vectorizer.fit_transform(texts)
    query_matrix = vectorizer.transform([row["query"] for row in queries])
    similarities = cosine_similarity(query_matrix, document_matrix)

    results: list[dict[str, object]] = []
    for query_index, query in enumerate(queries):
        scores = [(documents[index]["doc_id"], float(score))
                  for index, score in enumerate(similarities[query_index])]
        scores.sort(key=lambda item: (-item[1], item[0]))
        for rank, (doc_id, score) in enumerate(scores[:10], start=1):
            results.append({"query_id": query["query_id"], "doc_id": doc_id, "rank": rank,
                            "score": round(score, 8), "corpus": corpus_csv.stem,
                            "model": "TFIDF-Cosine"})
    output_csv.parent.mkdir(parents=True, exist_ok=True)
    fields = ["query_id", "doc_id", "rank", "score", "corpus", "model"]
    with output_csv.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(results)
    return results
