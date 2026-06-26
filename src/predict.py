from __future__ import annotations

import argparse
import csv
from pathlib import Path
from time import perf_counter

try:
    from .utils import (
        class_display_names,
        list_images,
        load_config,
        names_from_model,
        prediction_reliability,
        resolve_path,
        topk_from_probs,
    )
except ImportError:
    from utils import (
        class_display_names,
        list_images,
        load_config,
        names_from_model,
        prediction_reliability,
        resolve_path,
        topk_from_probs,
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="草本药材图片分类预测")
    parser.add_argument("--config", default="configs/default.yaml", help="配置文件路径")
    parser.add_argument("--model", default=None, help="模型权重路径")
    parser.add_argument("--source", required=True, help="图片或图片文件夹路径")
    parser.add_argument("--topk", type=int, default=None, help="输出前K名类别")
    parser.add_argument("--save-csv", default=None, help="可选：保存批量预测 CSV")
    return parser.parse_args()


def import_yolo():
    try:
        from ultralytics import YOLO
    except ImportError as exc:
        raise SystemExit(
            "缺少 ultralytics，请先在 yolov26 环境执行: pip install -r requirements.txt"
        ) from exc
    return YOLO


def predict_one(
    model,
    image_path: Path,
    topk: int,
    display_names: dict[str, str] | None = None,
    min_confidence: float = 0.6,
    min_margin: float = 0.15,
    imgsz: int | None = None,
) -> dict:
    started = perf_counter()
    predict_args = {"verbose": False}
    if imgsz:
        predict_args["imgsz"] = imgsz
    result = model(str(image_path), **predict_args)[0]
    elapsed_ms = (perf_counter() - started) * 1000
    names = names_from_model(model)
    rows = topk_from_probs(names, result.probs, topk, display_names)
    best = rows[0]
    reliability = prediction_reliability(rows, min_confidence, min_margin)
    return {
        "image": str(image_path),
        "best_class": best["class_name"],
        "best_display_class": best["display_name"],
        "best_confidence": best["confidence"],
        "is_uncertain": not reliability["is_reliable"],
        "min_confidence": min_confidence,
        "min_margin": min_margin,
        "reliability": reliability,
        "elapsed_ms": elapsed_ms,
        "topk": rows,
    }


def print_prediction(prediction: dict) -> None:
    print(f"\n图片: {prediction['image']}")
    if prediction["is_uncertain"]:
        reasons = "；".join(prediction["reliability"].get("reasons", []))
        print(f"无法可靠识别: {reasons}")
        print("可能不在当前40类药材库，候选结果仅供人工参考。")
        print(
            f"候选1: {prediction['best_display_class']} ({prediction['best_confidence']:.2%})，"
            f"前两名差距 {prediction['reliability'].get('margin', 0):.2%}"
        )
    else:
        print(f"最佳类别: {prediction['best_display_class']} ({prediction['best_confidence']:.2%})")
    print(f"推理耗时: {prediction['elapsed_ms']:.1f} ms")
    for row in prediction["topk"]:
        print(f"  第{row['rank']}名: {row['display_name']} - {row['confidence']:.2%}")


def save_csv(predictions: list[dict], output_path: str | Path) -> None:
    path = resolve_path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["图片", "排名", "类别编号", "原始标签", "中文类别", "置信度", "是否不可靠", "不可靠原因", "推理耗时ms"])
        for prediction in predictions:
            reasons = "；".join(prediction["reliability"].get("reasons", []))
            for row in prediction["topk"]:
                writer.writerow(
                    [
                        prediction["image"],
                        row["rank"],
                        row["class_id"],
                        row["class_name"],
                        row["display_name"],
                        f"{row['confidence']:.6f}",
                        prediction["is_uncertain"],
                        reasons,
                        f"{prediction['elapsed_ms']:.3f}",
                    ]
                )


def main() -> None:
    args = parse_args()
    config = load_config(args.config)
    model_path = args.model or config.get("model", {}).get("best_weights")
    if not model_path:
        raise SystemExit("请通过 --model 指定模型权重路径。")
    source = resolve_path(args.source)
    topk = args.topk or int(config.get("predict", {}).get("topk", 5))
    min_confidence = float(config.get("predict", {}).get("min_confidence", 0.6))
    min_margin = float(config.get("predict", {}).get("min_margin", 0.15))
    imgsz = int(config.get("predict", {}).get("imgsz", 224))
    display_names = class_display_names(config)

    images = list_images(source)
    if not images:
        raise SystemExit(f"未找到图片: {source}")

    YOLO = import_yolo()
    model = YOLO(str(resolve_path(model_path)))
    predictions = [predict_one(model, image, topk, display_names, min_confidence, min_margin, imgsz) for image in images]
    for prediction in predictions:
        print_prediction(prediction)

    if args.save_csv:
        save_csv(predictions, args.save_csv)
        print(f"\n批量预测结果已保存: {resolve_path(args.save_csv)}")


if __name__ == "__main__":
    main()
