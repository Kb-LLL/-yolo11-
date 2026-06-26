from __future__ import annotations

import argparse
from pathlib import Path
from time import perf_counter

import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import accuracy_score, confusion_matrix, precision_recall_fscore_support

try:
    from .utils import (
        image_extensions_from_config,
        list_images,
        load_config,
        names_from_model,
        resolve_path,
        save_json,
        topk_from_probs,
        validate_dataset,
    )
except ImportError:
    from utils import (
        image_extensions_from_config,
        list_images,
        load_config,
        names_from_model,
        resolve_path,
        save_json,
        topk_from_probs,
        validate_dataset,
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="评估草本药材 YOLO 分类模型")
    parser.add_argument("--config", default="configs/default.yaml", help="配置文件路径")
    parser.add_argument("--model", default=None, help="模型权重路径")
    parser.add_argument("--data", default=None, help="数据集根目录，需包含 test 子目录")
    parser.add_argument("--output-dir", default=None, help="评估结果输出目录")
    parser.add_argument("--topk", type=int, default=None, help="额外统计前K名准确率")
    return parser.parse_args()


def import_yolo():
    try:
        from ultralytics import YOLO
    except ImportError as exc:
        raise SystemExit(
            "缺少 ultralytics，请先在 yolov26 环境执行: pip install -r requirements.txt"
        ) from exc
    return YOLO


def plot_confusion_matrix(cm: np.ndarray, labels: list[str], output_path: Path, normalize: bool) -> None:
    matrix = cm.astype(float)
    if normalize:
        row_sums = matrix.sum(axis=1, keepdims=True)
        matrix = np.divide(matrix, row_sums, out=np.zeros_like(matrix), where=row_sums != 0)

    size = max(10, min(28, len(labels) * 0.38))
    fig, ax = plt.subplots(figsize=(size, size))
    image = ax.imshow(matrix, interpolation="nearest", cmap="Greens")
    fig.colorbar(image, ax=ax, fraction=0.046, pad=0.04)
    ax.set_title("Confusion Matrix")
    ax.set_xlabel("Predicted label")
    ax.set_ylabel("True label")
    ax.set_xticks(np.arange(len(labels)))
    ax.set_yticks(np.arange(len(labels)))
    ax.set_xticklabels(labels, rotation=90, fontsize=7)
    ax.set_yticklabels(labels, fontsize=7)
    fig.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=220)
    plt.close(fig)


def main() -> None:
    args = parse_args()
    config = load_config(args.config)
    if args.data:
        config.setdefault("data", {})["root"] = args.data

    summary = validate_dataset(config, require_test=True)
    model_path = args.model or config.get("model", {}).get("best_weights")
    if not model_path:
        raise SystemExit("请通过 --model 指定模型权重路径。")

    output_dir = resolve_path(args.output_dir or config.get("evaluate", {}).get("output_dir", "outputs/evaluation"))
    topk = args.topk or int(config.get("predict", {}).get("topk", 5))
    predict_imgsz = int(config.get("predict", {}).get("imgsz", 224))
    test_dir = summary.root / config.get("data", {}).get("test", "test")
    extensions = image_extensions_from_config(config)
    images = list_images(test_dir, extensions)
    if not images:
        raise SystemExit(f"测试集无图片: {test_dir}")

    labels = sorted(summary.splits["test"])
    class_to_id = {name: idx for idx, name in enumerate(labels)}

    YOLO = import_yolo()
    model = YOLO(str(resolve_path(model_path)))
    model_names = names_from_model(model)
    model_name_to_id = {name: idx for idx, name in model_names.items()}

    y_true: list[int] = []
    y_pred: list[int] = []
    topk_hits = 0
    per_class = {
        name: {"total": 0, "top1_correct": 0, f"top{topk}_correct": 0}
        for name in labels
    }
    started = perf_counter()

    for image in images:
        true_name = image.parent.name
        result = model(str(image), imgsz=predict_imgsz, verbose=False)[0]
        rows = topk_from_probs(model_names, result.probs, topk)
        pred_name = rows[0]["class_name"]

        if true_name not in class_to_id:
            continue
        if pred_name not in class_to_id and pred_name in model_name_to_id:
            pred_id = model_name_to_id[pred_name]
        else:
            pred_id = class_to_id.get(pred_name, -1)

        y_true.append(class_to_id[true_name])
        y_pred.append(pred_id)
        topk_hit = any(row["class_name"] == true_name for row in rows)
        per_class[true_name]["total"] += 1
        if pred_name == true_name:
            per_class[true_name]["top1_correct"] += 1
        if topk_hit:
            per_class[true_name][f"top{topk}_correct"] += 1
            topk_hits += 1

    elapsed = perf_counter() - started
    valid_pairs = [(t, p) for t, p in zip(y_true, y_pred) if p >= 0]
    if not valid_pairs:
        raise SystemExit("评估失败：模型类别名与数据集类别名不匹配。")

    y_true_valid = [item[0] for item in valid_pairs]
    y_pred_valid = [item[1] for item in valid_pairs]
    accuracy = accuracy_score(y_true_valid, y_pred_valid)
    precision, recall, f1, _ = precision_recall_fscore_support(
        y_true_valid,
        y_pred_valid,
        labels=list(range(len(labels))),
        average="macro",
        zero_division=0,
    )
    cm = confusion_matrix(y_true_valid, y_pred_valid, labels=list(range(len(labels))))

    metrics = {
        "dataset": str(summary.root),
        "model": str(resolve_path(model_path)),
        "test_images": len(y_true_valid),
        "classes": len(labels),
        "imgsz": predict_imgsz,
        "accuracy": float(accuracy),
        "macro_precision": float(precision),
        "macro_recall": float(recall),
        "macro_f1": float(f1),
        f"top{topk}_accuracy": float(topk_hits / max(1, len(y_true))),
        "elapsed_seconds": elapsed,
        "images_per_second": len(y_true_valid) / elapsed if elapsed > 0 else 0,
        "per_class": {
            name: {
                "total": values["total"],
                "top1_correct": values["top1_correct"],
                "top1_accuracy": values["top1_correct"] / values["total"] if values["total"] else 0,
                f"top{topk}_correct": values[f"top{topk}_correct"],
                f"top{topk}_accuracy": values[f"top{topk}_correct"] / values["total"] if values["total"] else 0,
            }
            for name, values in per_class.items()
        },
    }

    output_dir.mkdir(parents=True, exist_ok=True)
    save_json(metrics, output_dir / "metrics.json")
    normalize = bool(config.get("evaluate", {}).get("normalize_confusion_matrix", True))
    plot_confusion_matrix(cm, labels, output_dir / "confusion_matrix.png", normalize=normalize)

    print("评估完成")
    for key, value in metrics.items():
        if key == "per_class":
            print("per_class: saved in metrics.json")
            continue
        print(f"{key}: {value}")
    print(f"指标文件: {output_dir / 'metrics.json'}")
    print(f"混淆矩阵: {output_dir / 'confusion_matrix.png'}")


if __name__ == "__main__":
    main()
