"""Atomic CSV and JSON persistence."""

import csv
import json
import os
import tempfile
from pathlib import Path
from typing import Any, Iterable

from .financial_models import BALANCE_COLUMNS, CSV_COLUMNS, AccountBalance, Transaction


def _atomic_write(path: Path, content: str) -> None:
    """Write text beside the destination and replace it atomically."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        "w", encoding="utf-8", newline="", dir=path.parent, delete=False
    ) as handle:
        temporary = Path(handle.name)
        handle.write(content)
    os.replace(temporary, path)


def write_transactions(path: Path, rows: Iterable[Transaction]) -> None:
    """Write a deterministic canonical CSV."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        "w", encoding="utf-8", newline="", dir=path.parent, delete=False
    ) as handle:
        temporary = Path(handle.name)
        writer = csv.DictWriter(handle, fieldnames=CSV_COLUMNS, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow(row.as_csv_row())
    os.replace(temporary, path)


def write_balances(path: Path, rows: Iterable[AccountBalance]) -> None:
    """Write dated account balance snapshots as a stable CSV."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        "w", encoding="utf-8", newline="", dir=path.parent, delete=False
    ) as handle:
        temporary = Path(handle.name)
        writer = csv.DictWriter(handle, fieldnames=BALANCE_COLUMNS, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow(row.as_csv_row())
    os.replace(temporary, path)


def load_cache(path: Path) -> dict[str, Any]:
    """Load a cache or return an empty version when it does not exist."""
    if not path.exists():
        return {"entries": {}}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {"entries": {}}
    return data if isinstance(data, dict) and isinstance(data.get("entries"), dict) else {"entries": {}}


def write_cache(path: Path, cache: dict[str, Any]) -> None:
    """Write cache state deterministically and atomically."""
    content = json.dumps(cache, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    _atomic_write(path, content)
