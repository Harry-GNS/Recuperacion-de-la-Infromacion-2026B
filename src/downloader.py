from __future__ import annotations

import csv
import hashlib
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, urlopen


UA = "Course-Information-Retrieval/1.0 (educational scraping)"


def download_one(url: str, timeout: int = 20) -> tuple[int, str, bytes]:
    request = Request(url, headers={"User-Agent": UA})
    started = time.monotonic()
    with urlopen(request, timeout=timeout) as response:
        status = response.status
        final_url = response.geturl()
        content_type = response.headers.get_content_type()
        data = response.read()
    elapsed = int((time.monotonic() - started) * 1000)
    return status, final_url, data


def download_all(
    urls_csv: Path,
    raw_dir: Path,
    log_csv: Path,
    delay_seconds: float = 1.0,
) -> list[dict[str, object]]:
    raw_dir.mkdir(parents=True, exist_ok=True)
    log_csv.parent.mkdir(parents=True, exist_ok=True)
    fields = [
        "doc_id", "source_url", "final_url", "status", "http_status",
        "fetched_at", "elapsed_ms", "bytes", "html_path", "sha256", "error",
    ]
    records: list[dict[str, object]] = []

    with urls_csv.open("r", encoding="utf-8", newline="") as handle:
        manifest = list(csv.DictReader(handle))

    for index, row in enumerate(manifest):
        identifier = row["doc_id"]
        source_url = row["source_url"]
        html_path = raw_dir / f"{identifier}.html"
        started = time.monotonic()
        fetched_at = datetime.now(timezone.utc).isoformat()
        record: dict[str, object] = {
            "doc_id": identifier,
            "source_url": source_url,
            "final_url": source_url,
            "status": "success",
            "http_status": 200,
            "fetched_at": fetched_at,
            "elapsed_ms": 0,
            "bytes": 0,
            "html_path": str(html_path),
            "sha256": "",
            "error": "",
        }
        try:
            http_status, final_url, data = download_one(source_url)
            elapsed = int((time.monotonic() - started) * 1000)
            if b"<html" not in data.lower():
                raise ValueError("response is not HTML")
            html_path.write_bytes(data)
            record.update({
                "final_url": final_url,
                "http_status": http_status,
                "elapsed_ms": elapsed,
                "bytes": len(data),
                "sha256": hashlib.sha256(data).hexdigest(),
            })
        except Exception as exc:
            record.update({
                "status": "failed",
                "http_status": getattr(exc, "code", ""),
                "elapsed_ms": int((time.monotonic() - started) * 1000),
                "error": str(exc),
            })
        records.append(record)
        if index + 1 < len(manifest):
            time.sleep(delay_seconds)

    with log_csv.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(records)
    return records
