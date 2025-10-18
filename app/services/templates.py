"""Template path management helpers."""

from __future__ import annotations

import json
from pathlib import Path
from threading import Lock
from typing import List

from app.core.config import get_settings

_lock = Lock()


def _template_file() -> Path:
    settings = get_settings()
    path = Path(settings.template_file).expanduser()
    if not path.parent.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_text(json.dumps({"paths": []}, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def load_templates() -> List[str]:
    with _lock:
        path = _template_file()
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            paths = data.get("paths", [])
            if isinstance(paths, list):
                return [str(p) for p in paths]
        except json.JSONDecodeError:
            pass
        return []


def save_templates(paths: List[str]) -> None:
    with _lock:
        path = _template_file()
        unique_paths: list[str] = []
        for item in paths:
            if item not in unique_paths:
                unique_paths.append(item)
        payload = json.dumps({"paths": unique_paths}, ensure_ascii=False, indent=2)
        path.write_text(payload, encoding="utf-8")


def add_template(path: str) -> List[str]:
    paths = load_templates()
    if path not in paths:
        paths.append(path)
        save_templates(paths)
    return paths


def delete_template(path: str) -> List[str]:
    paths = load_templates()
    if path in paths:
        paths.remove(path)
        save_templates(paths)
    return paths
