"""可用推理模型目录。"""
import json
import os
from pathlib import Path

from app.config import settings
from app.services.platform.model_registry_service import resolve_active_paths


def list_available_models() -> list[dict]:
    default_id = "segformer-ucmerced-v1"
    active = resolve_active_paths() or {}
    model_path = active.get("model_path") or settings.segformer_model_path
    exp_path_str = active.get("experiment_record_path") or settings.segformer_experiment_record_path
    weight_exists = os.path.isfile(model_path)
    display_name = "SegFormer · UCMerced 21类"
    version = "v1"

    exp_path = Path(exp_path_str)
    if exp_path.exists():
        try:
            record = json.loads(exp_path.read_text(encoding="utf-8"))
            display_name = record.get("model_name", display_name)
            version = record.get("version", version)
        except json.JSONDecodeError:
            pass

    return [
        {
            "id": default_id,
            "name": display_name,
            "version": version,
            "available": weight_exists,
            "description": (
                "已加载权重，可进行单图语义分割"
                if weight_exists
                else "权重文件缺失，请放置 best_model.pth 后重启后端"
            ),
        },
    ]
