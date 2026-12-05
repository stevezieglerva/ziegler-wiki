"""Maintained YNAB category configuration."""

import hashlib
import json
from pathlib import Path


def load_category_config(path: Path) -> tuple[list[str], str]:
    """Load active labels and a version derived from their exact order."""
    data = json.loads(path.read_text(encoding="utf-8"))
    labels = []
    for item in data.get("categories", []):
        label = str(item["label"])
        marker = label.casefold()
        if item.get("active") and "❌" not in label and "delete" not in marker:
            labels.append(label)
    payload = json.dumps(labels, ensure_ascii=False, separators=(",", ":"))
    version = hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]
    return labels, version
