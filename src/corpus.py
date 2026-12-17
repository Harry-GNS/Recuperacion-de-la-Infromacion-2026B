from __future__ import annotations

import csv
import re
from pathlib import Path

from bs4 import BeautifulSoup


def visible_text(html: bytes) -> str:
    soup = BeautifulSoup(html, "html.parser")
    for node in soup(["script", "style", "noscript"]):
        node.decompose()
    return re.sub(r"\s+", " ", soup.get_text(" ", strip=True)).strip()


def build_corpora(raw_dir: Path, classical_csv: Path, output_dir: Path, sample_ids: set[str] | None = None) -> dict[str, list[dict[str, str]]]:
    output_dir.mkdir(parents=True, exist_ok=True)
    with classical_csv.open("r", encoding="utf-8", newline="") as handle:
        classical = {row["doc_id"]: row for row in csv.DictReader(handle)}

    corpora: dict[str, list[dict[str, str]]] = {"A": [], "B": [], "C": []}
    for html_path in sorted(raw_dir.glob("*.html")):
        doc_identifier = html_path.stem
        if sample_ids is not None and doc_identifier not in sample_ids:
            continue
        corpora["A"].append({"doc_id": doc_identifier, "text": visible_text(html_path.read_bytes())})
        row = classical.get(doc_identifier, {})
        selective = " ".join(filter(None, [row.get("title"), row.get("category"), row.get("description")]))
        corpora["B"].append({"doc_id": doc_identifier, "text": selective})

    for name in ("A", "B", "C"):
        if name == "C" and not (output_dir / "C.csv").exists():
            corpora["C"] = []
        path = output_dir / f"{name}.csv"
        with path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=["doc_id", "text"])
            writer.writeheader()
            writer.writerows(corpora[name])
    return corpora
