from __future__ import annotations

"""
本地存储实现。

用于开发环境或未启用对象存储时的统一存储后端。
接口设计尽量与 MinIO 保持一致，便于通过工厂无缝切换。
"""

import mimetypes
import tempfile
from pathlib import Path

from app.config import settings
from app.utils.file_utils import build_static_url


class LocalStorage:
    def __init__(self):
        self.static_root = Path(settings.static_dir)
        self.static_root.mkdir(parents=True, exist_ok=True)

    def _resolve_path(self, object_key: str) -> Path:
        normalized = object_key.strip("/\\").replace("\\", "/")
        path = self.static_root / Path(normalized)
        path.parent.mkdir(parents=True, exist_ok=True)
        return path

    def upload_bytes(
        self,
        content: bytes,
        object_key: str,
        content_type: str | None = None,
    ) -> str:
        path = self._resolve_path(object_key)
        path.write_bytes(content)
        return object_key

    def upload_file(
        self,
        local_path: str | Path,
        object_key: str,
        content_type: str | None = None,
    ) -> str:
        source = Path(local_path)
        content = source.read_bytes()
        return self.upload_bytes(content, object_key, content_type=content_type)

    def download_to_temp(self, object_key: str, suffix: str | None = None) -> Path:
        source = self._resolve_path(object_key)
        if not source.is_file():
            raise FileNotFoundError(f"本地存储对象不存在: {object_key}")

        temp = tempfile.NamedTemporaryFile(
            delete=False,
            suffix=suffix or source.suffix,
        )
        temp.close()
        temp_path = Path(temp.name)
        temp_path.write_bytes(source.read_bytes())
        return temp_path

    def open_bytes(self, object_key: str) -> bytes:
        path = self._resolve_path(object_key)
        if not path.is_file():
            raise FileNotFoundError(f"本地存储对象不存在: {object_key}")
        return path.read_bytes()

    def delete(self, object_key: str) -> None:
        path = self._resolve_path(object_key)
        if path.exists() and path.is_file():
            path.unlink()

    def exists(self, object_key: str) -> bool:
        return self._resolve_path(object_key).is_file()

    def get_url(self, object_key: str) -> str:
        normalized = object_key.strip("/\\").replace("\\", "/")
        return build_static_url(*normalized.split("/"))

    def guess_content_type(self, object_key: str) -> str:
        content_type, _ = mimetypes.guess_type(object_key)
        return content_type or "application/octet-stream"
