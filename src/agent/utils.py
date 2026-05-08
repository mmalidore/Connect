from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path
from typing import Iterable, List


def safe_iso_date(value: str) -> str:
    try:
        dt = datetime.fromisoformat(value)
        return dt.date().isoformat()
    except ValueError:
        try:
            dt = datetime.strptime(value, "%Y-%m-%d %H:%M:%S")
            return dt.date().isoformat()
        except ValueError:
            return datetime.utcnow().date().isoformat()


def chunk_text(text: str, chunk_size: int = 600, overlap: int = 100) -> List[str]:
    normalized = re.sub(r"\s+", " ", text.strip())
    if len(normalized) <= chunk_size:
        return [normalized]

    chunks: List[str] = []
    start = 0
    while start < len(normalized):
        end = min(start + chunk_size, len(normalized))
        chunks.append(normalized[start:end].strip())
        start = max(0, end - overlap)
    return chunks


def ensure_directory(path: str) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)


def write_json_file(path: str, data: Any) -> None:
    ensure_directory(path)
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2, ensure_ascii=False)


def load_json_file(path: str, default: Any):
    file = Path(path)
    if not file.exists():
        ensure_directory(path)
        write_json_file(path, default)
        return default
    with open(file, "r", encoding="utf-8") as handle:
        return json.load(handle)
