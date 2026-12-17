from __future__ import annotations

import csv
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin

from bs4 import BeautifulSoup


FIELDS = [
    "doc_id", "book_id", "title", "category", "description", "price",
    "currency", "rating", "available_stock", "number_of_reviews",
    "image_url", "source_url", "scraped_at",
]


def clean_text(value: str | None) -> str | None:
    if value is None:
        return None
    value = re.sub(r"\s+", " ", value).strip()
    return value or None


def extract_product(html: bytes, source_url: str, doc_identifier: str) -> dict[str, object]:
    soup = BeautifulSoup(html, "html.parser")
    title = clean_text(soup.select_one("div.product_main h1").get_text(" ", strip=True)) if soup.select_one("div.product_main h1") else None
    category_parts = soup.select("ul.breadcrumb li a")
    category = clean_text(category_parts[-1].get_text(" ", strip=True)) if len(category_parts) >= 3 else None

    description_node = soup.select_one("#product_description")
    description = None
    if description_node:
        paragraph = description_node.find_next_sibling("p")
        description = clean_text(paragraph.get_text(" ", strip=True)) if paragraph else None

    table = {row.find("th").get_text(strip=True): row.find("td").get_text(" ", strip=True)
             for row in soup.select("table.table tr") if row.find("th") and row.find("td")}
    price_text = table.get("Price (incl. tax)")
    price_match = re.search(r"([0-9]+(?:\.[0-9]+)?)", price_text or "")
    price = float(price_match.group(1)) if price_match else None
    currency_match = re.search(r"[^\d\s.,]+", price_text or "")
    currency = "GBP" if currency_match and currency_match.group(0) == "£" else None

    rating_node = soup.select_one("p.star-rating")
    rating = None
    if rating_node:
        classes = set(rating_node.get("class", []))
        names = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}
        rating = next((value for name, value in names.items() if name in classes), None)

    stock_match = re.search(r"\(([0-9]+)\s+available\)", table.get("Availability", "") or "", re.I)
    stock = int(stock_match.group(1)) if stock_match else None
    reviews = table.get("Number of reviews")
    review_count = int(reviews) if reviews and reviews.isdigit() else None

    image_node = soup.select_one("div.item.active img") or soup.select_one("div#product_gallery img")
    if image_node is None:
        image_node = soup.select_one("div.carousel-inner img")
    image_url = urljoin(source_url, image_node["src"]) if image_node and image_node.get("src") else None

    return {
        "doc_id": doc_identifier,
        "book_id": clean_text(table.get("UPC")),
        "title": title,
        "category": category,
        "description": description,
        "price": price,
        "currency": currency,
        "rating": rating,
        "available_stock": stock,
        "number_of_reviews": review_count,
        "image_url": image_url,
        "source_url": source_url,
        "scraped_at": datetime.now(timezone.utc).isoformat(),
    }


def scrape_all(urls_csv: Path, raw_dir: Path, output_csv: Path) -> list[dict[str, object]]:
    output_csv.parent.mkdir(parents=True, exist_ok=True)
    rows: list[dict[str, object]] = []
    with urls_csv.open("r", encoding="utf-8", newline="") as handle:
        manifest = list(csv.DictReader(handle))
    for item in manifest:
        html_path = raw_dir / f"{item['doc_id']}.html"
        if not html_path.exists():
            continue
        try:
            rows.append(extract_product(html_path.read_bytes(), item["source_url"], item["doc_id"]))
        except Exception as exc:
            rows.append({"doc_id": item["doc_id"], "source_url": item["source_url"],
                         "scraped_at": datetime.now(timezone.utc).isoformat(), "_error": str(exc)})

    fieldnames = FIELDS
    with output_csv.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow({field: row.get(field, "") for field in fieldnames})
    return rows
