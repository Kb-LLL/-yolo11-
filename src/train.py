from __future__ import annotations

import argparse
from pathlib import Path

try:
    from .utils import load_config, resolve_path, set_seed, validate_dataset
except ImportError:
    from utils import load_config, resolve_path, set_seed, validate_dataset


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="训练草本药材 YOLO 分类模型")
    parser.add_argument("--config", default="configs/default.yaml", help="配置文件路径")
    parser.add_argument("--epochs", type=int, default=None, help="覆盖配置中的训练轮数")
    parser.add_argument("--batch", type=int, default=None, help="覆盖配置中的 batch size")
    parser.add_argument("--imgsz", type=int, default=None, help="覆盖配置中的输入尺寸")
    parser.add_argument("--device", default=None, help="训练设备，如 0、cpu；默认使用配置")
    parser.add_argument("--model", default=None, help="预训练分类模型权重")
    parser.add_argument("--name", default=None, help="训练 run 名称")
    parser.add_argument("--lr0", type=float, default=None, help="override initial learning rate")
    parser.add_argument("--patience", type=int, default=None, help="override early stopping patience")
    return parser.parse_args()


def import_yolo():
    try:
        from ultralytics import YOLO
    except ImportError as exc:
        raise SystemExit(
            "缺少 ultralytics，请先在 yolov26 环境执行: pip install -r requirements.txt"
        ) from exc
    return YOLO


def patch_classification_scanner() -> None:
    """Patch Ultralytics classification image scanning to avoid ThreadPool.

    The sandboxed Windows environment can block multiprocessing pipes used by
    Ultralytics' ThreadPool image scanner. Sequential scanning is slower on the
    first run but reliable, and normal local runs still behave the same after
    image verification completes.
    """
    try:
        import ultralytics.data.dataset as ds
    except ImportError:
        return

    def verify_images_sequential(self):
        valid_samples = []
        nf = nc = 0
        msgs = []
        for sample in self.samples:
            verified_sample, nf_file, nc_file, msg = ds.verify_image((sample, self.prefix))
            if nf_file:
                valid_samples.append(verified_sample)
            if msg:
                msgs.append(msg)
            nf += nf_file
            nc += nc_file
        if msgs:
            ds.LOGGER.info("\n".join(msgs))
        ds.LOGGER.info(f"{self.prefix}Sequential scan complete: {nf} images, {nc} corrupt")
        return valid_samples

    ds.ClassificationDataset.verify_images = verify_images_sequential


def main() -> None:
    args = parse_args()
    config = load_config(args.config)
    summary = validate_dataset(config, require_test=False)
    seed = int(config.get("project", {}).get("seed", 42))
    set_seed(seed)

    model_cfg = config.get("model", {})
    train_cfg = config.get("train", {})
    model_name = args.model or model_cfg.get("pretrained", "yolo11n-cls.pt")
    epochs = args.epochs or int(train_cfg.get("epochs", 30))
    batch = args.batch or int(train_cfg.get("batch", 32))
    imgsz = args.imgsz or int(train_cfg.get("imgsz", 224))
    lr0 = args.lr0 if args.lr0 is not None else float(train_cfg.get("lr0", 0.001))
    patience = args.patience if args.patience is not None else int(train_cfg.get("patience", 8))
    device = args.device or train_cfg.get("device", "auto")
    if device == "auto":
        device = None
    run_name = args.name or model_cfg.get("run_name", "yolo_herb")
    output_dir = resolve_path(model_cfg.get("output_dir", "runs/herb_cls"))

    print("数据集检查通过")
    print(f"数据集路径: {summary.root}")
    print(f"类别数量: {len(summary.classes)}")
    print(f"图片总数: {summary.total_images}")
    print(f"模型: {model_name}")
    print(
        f"训练参数: epochs={epochs}, batch={batch}, imgsz={imgsz}, "
        f"lr0={lr0}, patience={patience}, optimizer={train_cfg.get('optimizer')}"
    )

    YOLO = import_yolo()
    patch_classification_scanner()
    model = YOLO(model_name)
    train_kwargs = {
        "data": str(summary.root),
        "epochs": epochs,
        "imgsz": imgsz,
        "batch": batch,
        "optimizer": train_cfg.get("optimizer", "AdamW"),
        "lr0": lr0,
        "patience": patience,
        "workers": int(train_cfg.get("workers", 4)),
        "amp": bool(train_cfg.get("amp", False)),
        "exist_ok": bool(train_cfg.get("exist_ok", False)),
        "project": str(output_dir),
        "name": str(run_name),
        "seed": seed,
    }
    if device is not None:
        train_kwargs["device"] = device

    results = model.train(**train_kwargs)

    save_dir = Path(getattr(results, "save_dir", Path(output_dir) / str(run_name)))
    best_path = save_dir / "weights" / "best.pt"
    print("训练完成")
    print(f"最佳模型权重: {best_path}")
    print(results)


if __name__ == "__main__":
    main()
