"""Safe JSON file storage with atomic writes and corruption backup."""

import json
import os
from pathlib import Path
import shutil
import tempfile
from typing import Any

from validator import Validator


class JsonStorage:
    """Manage reading and atomic writing of JSON files in data/."""

    def __init__(self, data_dir: Path | None = None) -> None:
        """Initialize storage rooted at data_dir (defaults to ./data)."""
        base = data_dir if data_dir is not None else Path(__file__).resolve().parent / "data"
        self._data_dir = Path(base)
        self._data_dir.mkdir(parents=True, exist_ok=True)

    def _resolve_path(self, filename: str) -> Path:
        """Validate filename and return its full path inside data_dir."""
        return self._data_dir / Validator.require_text(filename, "Filename")

    def _read_json(self, path: Path) -> tuple[Any, bool]:
        """Read and parse JSON from path; return (data, ok)."""
        try:
            with path.open("r", encoding="utf-8") as handle:
                return json.load(handle), True
        except (OSError, json.JSONDecodeError, ValueError):
            return None, False

    def load_json(self, filename: str) -> tuple[Any, str | None]:
        """Load JSON from filename; return (data, warning) without crashing."""
        path = self._resolve_path(filename)
        if not path.exists():
            return None, f"Không tìm thấy tệp dữ liệu {filename}."
        data, ok = self._read_json(path)
        if ok:
            return data, None
        return None, f"Tệp {filename} bị hỏng hoặc sai định dạng JSON."

    def load_json_with_backup(self, filename: str) -> tuple[Any, str | None]:
        """Load JSON, backing up corrupted files as .bak; missing file is silent."""
        path = self._resolve_path(filename)
        if not path.exists():
            return None, None
        data, ok = self._read_json(path)
        if ok:
            return data, None
        backup_path = path.with_name(f"{path.name}.bak")
        try:
            shutil.copy2(path, backup_path)
        except OSError:
            pass
        return (
            None,
            f"Tệp {filename} bị hỏng, đã sao lưu thành {backup_path.name} và khởi tạo lại.",
        )

    def save_json(self, filename: str, payload: Any) -> None:
        """Atomically write payload as UTF-8 JSON using a temporary file."""
        path = self._resolve_path(filename)
        self._data_dir.mkdir(parents=True, exist_ok=True)
        fd, tmp_name = tempfile.mkstemp(
            dir=str(self._data_dir), prefix=f".{path.stem}_", suffix=".tmp"
        )
        tmp_path = Path(tmp_name)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                json.dump(payload, handle, ensure_ascii=False, indent=2)
                handle.write("\n")
            os.replace(tmp_path, path)
        except Exception:
            if tmp_path.exists():
                tmp_path.unlink(missing_ok=True)
            raise
