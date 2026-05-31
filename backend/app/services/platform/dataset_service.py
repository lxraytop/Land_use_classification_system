"""数据集发现与注册。"""
import json
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import PlatformDataset
from app.utils.paths import Paths


def _count_split_images(split: str) -> int:
    images_dir = Paths.ucmerced_processed_data() / split / "images"
    if not images_dir.is_dir():
        return 0
    return sum(1 for p in images_dir.iterdir() if p.is_file())


def _load_dataset_stats() -> dict:
    stats_path = Paths.ucmerced_metadata() / "dataset_stats.json"
    if not stats_path.is_file():
        return {}
    try:
        return json.loads(stats_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


def build_ucmerced_dataset_item() -> dict:
    stats = _load_dataset_stats()
    train_n = _count_split_images("train")
    val_n = _count_split_images("val")
    test_n = _count_split_images("test")
    ready = train_n > 0 and val_n > 0
    return {
        "id": "ucmerced_seg",
        "name": stats.get("dataset_name", "ucmerced_landuse_seg"),
        "description": "UCMerced 土地利用语义分割（21 类，伪掩膜）",
        "source": "builtin",
        "path": str(Paths.ucmerced_processed_data()),
        "ready": ready,
        "stats": {
            "total_samples": stats.get("total_samples"),
            "train_count": train_n or stats.get("train_count"),
            "val_count": val_n or stats.get("val_count"),
            "test_count": test_n or stats.get("test_count"),
            "num_classes": stats.get("num_classes", 21),
        },
        "metadata_dir": str(Paths.ucmerced_metadata()),
    }


def list_datasets(db: Session) -> list[dict]:
    items = [build_ucmerced_dataset_item()]
    rows = db.scalars(select(PlatformDataset).order_by(PlatformDataset.id)).all()
    for row in rows:
        items.append(
            {
                "id": f"db-{row.id}",
                "name": row.name,
                "description": row.description,
                "source": "registered",
                "ready": False,
                "created_at": row.created_at.isoformat() if row.created_at else None,
            }
        )
    return items


def create_dataset(db: Session, name: str, description: str | None = None) -> dict:
    record = PlatformDataset(name=name, description=description)
    db.add(record)
    db.commit()
    db.refresh(record)
    return {
        "id": f"db-{record.id}",
        "name": record.name,
        "description": record.description,
        "source": "registered",
        "ready": False,
        "created_at": record.created_at.isoformat() if record.created_at else None,
    }


def dataset_ready_for_training() -> tuple[bool, str]:
    item = build_ucmerced_dataset_item()
    if item["ready"]:
        return True, ""
    return (
        False,
        "训练数据未就绪：请将 processed/ucmerced_seg 的 train/val 目录补齐，"
        "或运行 scripts/setup_phase5_data.py 从组长仓库链接数据。",
    )
