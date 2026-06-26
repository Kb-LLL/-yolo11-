from __future__ import annotations

import json
import random
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable

import numpy as np
import yaml


IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp"}


@dataclass(frozen=True)
class DatasetSummary:
    root: Path
    splits: dict[str, dict[str, int]]
    classes: list[str]
    total_images: int


def project_root() -> Path:
    return Path(__file__).resolve().parents[1]


def resolve_path(path: str | Path, base: Path | None = None) -> Path:
    raw = Path(path)
    if raw.is_absolute():
        return raw
    return ((base or project_root()) / raw).resolve()


def load_config(config_path: str | Path = "configs/default.yaml") -> dict[str, Any]:
    path = resolve_path(config_path)
    with path.open("r", encoding="utf-8") as f:
        config = yaml.safe_load(f) or {}
    return config


def save_json(data: Any, output_path: str | Path) -> None:
    path = resolve_path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def image_extensions_from_config(config: dict[str, Any]) -> set[str]:
    values = config.get("data", {}).get("image_extensions", IMAGE_EXTENSIONS)
    return {str(item).lower() for item in values}


def class_display_names(config: dict[str, Any], language: str = "zh") -> dict[str, str]:
    values = config.get("labels", {}).get(language, {})
    return {str(key): str(value) for key, value in values.items()}


def display_class_name(class_name: str, display_names: dict[str, str] | None = None) -> str:
    if display_names and class_name in display_names:
        return display_names[class_name]
    return class_name.replace("_", " ")


def is_image(path: Path, extensions: Iterable[str] = IMAGE_EXTENSIONS) -> bool:
    return path.is_file() and path.suffix.lower() in set(extensions)


def list_images(path: str | Path, extensions: Iterable[str] = IMAGE_EXTENSIONS) -> list[Path]:
    root = resolve_path(path)
    allowed = {str(ext).lower() for ext in extensions}
    if root.is_file():
        return [root] if is_image(root, allowed) else []
    if not root.exists():
        return []
    return sorted(p for p in root.rglob("*") if is_image(p, allowed))


def split_path(config: dict[str, Any], split: str) -> Path:
    data_cfg = config.get("data", {})
    root = resolve_path(data_cfg.get("root", "data/IndianMedicinalPlant"))
    split_name = data_cfg.get(split, split)
    return (root / split_name).resolve()


def class_counts(split_dir: str | Path, extensions: Iterable[str] = IMAGE_EXTENSIONS) -> dict[str, int]:
    root = resolve_path(split_dir)
    if not root.exists():
        return {}
    counts: dict[str, int] = {}
    for child in sorted(root.iterdir()):
        if child.is_dir():
            counts[child.name] = len(list_images(child, extensions))
    return counts


def inspect_dataset(config: dict[str, Any]) -> DatasetSummary:
    extensions = image_extensions_from_config(config)
    data_cfg = config.get("data", {})
    root = resolve_path(data_cfg.get("root", "data/IndianMedicinalPlant"))
    splits: dict[str, dict[str, int]] = {}
    class_sets: list[set[str]] = []

    for split in ("train", "val", "test"):
        path = split_path(config, split)
        counts = class_counts(path, extensions)
        splits[split] = counts
        if counts:
            class_sets.append(set(counts))

    classes = sorted(class_sets[0]) if class_sets else []
    total_images = sum(sum(counts.values()) for counts in splits.values())
    return DatasetSummary(root=root, splits=splits, classes=classes, total_images=total_images)


def validate_dataset(config: dict[str, Any], require_test: bool = True) -> DatasetSummary:
    summary = inspect_dataset(config)
    required = ("train", "val", "test") if require_test else ("train", "val")

    missing_splits = [split for split in required if not summary.splits.get(split)]
    if missing_splits:
        joined = ", ".join(missing_splits)
        raise FileNotFoundError(f"数据集缺少有效划分目录或图片: {joined}")

    reference = set(summary.splits[required[0]])
    for split in required[1:]:
        current = set(summary.splits[split])
        if current != reference:
            missing = sorted(reference - current)
            extra = sorted(current - reference)
            raise ValueError(f"{split} 类别与 {required[0]} 不一致，缺少: {missing}, 额外: {extra}")

    if len(reference) < 3:
        raise ValueError("类别数不足 3 类，不满足课程设计要求。")
    if summary.total_images < 1000:
        raise ValueError("图片总数不足 1000 张，不满足课程设计要求。")

    return summary


def set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)


def topk_from_probs(
    names: dict[int, str] | list[str],
    probs: Any,
    topk: int = 5,
    display_names: dict[str, str] | None = None,
) -> list[dict[str, Any]]:
    data = getattr(probs, "data", probs)
    if hasattr(data, "detach"):
        scores = data.detach().cpu().numpy()
    else:
        scores = np.asarray(data, dtype=float)

    scores = scores.reshape(-1)
    k = min(max(1, int(topk)), len(scores))
    indices = np.argsort(scores)[::-1][:k]

    rows: list[dict[str, Any]] = []
    for rank, idx in enumerate(indices, start=1):
        if isinstance(names, dict):
            label = names.get(int(idx), str(idx))
        else:
            label = names[int(idx)] if int(idx) < len(names) else str(idx)
        confidence = float(scores[int(idx)])
        rows.append(
            {
                "rank": rank,
                "class_id": int(idx),
                "class_name": str(label),
                "display_name": display_class_name(str(label), display_names),
                "confidence": confidence,
                "confidence_percent": confidence * 100,
            }
        )
    return rows


def prediction_reliability(
    rows: list[dict[str, Any]],
    min_confidence: float = 0.7,
    min_margin: float = 0.15,
) -> dict[str, Any]:
    if not rows:
        return {
            "is_reliable": False,
            "reasons": ["没有得到有效预测"],
            "margin": 0.0,
            "second_confidence": 0.0,
        }

    best_confidence = float(rows[0].get("confidence", 0.0))
    second_confidence = float(rows[1].get("confidence", 0.0)) if len(rows) > 1 else 0.0
    margin = best_confidence - second_confidence
    reasons: list[str] = []

    if best_confidence < min_confidence:
        reasons.append(f"最高置信度低于 {min_confidence:.0%}")
    if len(rows) > 1 and margin < min_margin:
        reasons.append(f"前两名置信度差距小于 {min_margin:.0%}")

    return {
        "is_reliable": not reasons,
        "reasons": reasons,
        "margin": margin,
        "second_confidence": second_confidence,
        "min_confidence": min_confidence,
        "min_margin": min_margin,
    }


def names_from_model(model: Any) -> dict[int, str]:
    names = getattr(model, "names", None)
    if isinstance(names, dict):
        return {int(k): str(v) for k, v in names.items()}
    if isinstance(names, list):
        return {idx: str(value) for idx, value in enumerate(names)}
    return {}


def dataset_summary_table(summary: DatasetSummary) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for split, counts in summary.splits.items():
        rows.append(
            {
                "split": split,
                "classes": len(counts),
                "images": sum(counts.values()),
                "min_per_class": min(counts.values()) if counts else 0,
                "max_per_class": max(counts.values()) if counts else 0,
            }
        )
    return rows
