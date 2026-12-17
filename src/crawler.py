from __future__ import annotations

import csv
import hashlib
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin, urlsplit, urlunsplit
from urllib.request import Request, urlopen

from bs4 import BeautifulSoup


BASE_URL = "https://books.toscrape.com/"
HOST = "books.toscrape.com"
UA = "Course-Information-Retrieval/1.0 (educational scraping)"


def normalize_url(url: str) -> str:
    parts = urlsplit(url)
    return urlunsplit((parts.scheme.lower(), parts.netloc.lower(), re.sub(r"/+", "/", parts.path), parts.query, ""))


def doc_id(url: str) -> str:
    return hashlib.sha256(normalize_url(url).encode("utf-8")).hexdigest()[:16]


def is_in_scope(url: str) -> bool:
    parsed = urlsplit(url)
    return parsed.scheme in {"http", "https"} and parsed.netloc.lower() == HOST


def fetch(url: str, timeout: int = 20) -> bytes:
    request = Request(url, headers={"User-Agent": UA})
    with urlopen(request, timeout=timeout) as response:
        if response.status >= 400:
            raise RuntimeError(f"HTTP {response.status} for {url}")
        return response.read()


def discover(start_url: str = BASE_URL, max_catalogue_pages: int = 50) -> list[dict[str, str]]:
    start_url = normalize_url(start_url)
    queue = [start_url]
    visited: set[str] = set()
    catalogue_pages: set[str] = set()
    rows: dict[str, dict[str, str]] = {}
    now = datetime.now(timezone.utc).isoformat()

    while queue and len(visited) < max_catalogue_pages:
        catalogue_url = queue.pop(0)
        catalogue_url = normalize_url(catalogue_url)
        if catalogue_url in visited:
            continue
        visited.add(catalogue_url)

        try:
            html = fetch(catalogue_url)
        except Exception:
            continue
        catalogue_pages.add(catalogue_url)
        soup = BeautifulSoup(html, "html.parser")

        for link in soup.select("article.product_pod h3 a"):
            href = link.get("href")
            if not href:
                continue
            source_url = normalize_url(urljoin(catalogue_url, href))
            if not is_in_scope(source_url):
                continue
            identifier = doc_id(source_url)
            rows.setdefault(identifier, {
                "doc_id": identifier,
                "source_url": source_url,
                "catalogue_url": catalogue_url,
                "discovered_at": now,
            })

        next_link = soup.select_one("li.next a")
        if next_link and next_link.get("href"):
            next_url = normalize_url(urljoin(catalogue_url, next_link["href"]))
            if is_in_scope(next_url) and next_url not in visited:
                queue.append(next_url)

        time.sleep(1.0)

    return list(rows.values())


def write_urls(rows: list[dict[str, str]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = ["doc_id", "source_url", "catalogue_url", "discovered_at"]
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
