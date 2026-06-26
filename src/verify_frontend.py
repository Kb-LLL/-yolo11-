from __future__ import annotations

import argparse
import threading
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

from .simple_web import SimpleHerbApp, find_available_port, make_handler
from .utils import class_display_names, load_config


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="验证备用网页前端上传识别接口")
    parser.add_argument("--config", default="configs/default.yaml", help="配置文件路径")
    parser.add_argument("--model", default=None, help="模型权重路径")
    parser.add_argument("--image", required=True, help="测试上传图片")
    parser.add_argument("--port", type=int, default=7860, help="起始端口")
    return parser.parse_args()


def build_multipart(image_path: Path, boundary: str) -> bytes:
    header = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="image"; filename="{image_path.name}"\r\n'
        "Content-Type: image/jpeg\r\n\r\n"
    ).encode("utf-8")
    footer = f"\r\n--{boundary}--\r\n".encode("utf-8")
    return header + image_path.read_bytes() + footer


def main() -> None:
    args = parse_args()
    image_path = Path(args.image).resolve()
    app_state = SimpleHerbApp(args.config, args.model)
    port = find_available_port(args.port)
    server = ThreadingHTTPServer(("127.0.0.1", port), make_handler(app_state))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    try:
        config = load_config(args.config)
        zh_labels = set(class_display_names(config).values())
        boundary = "----codexboundary"
        request = urllib.request.Request(
            f"http://127.0.0.1:{port}/predict",
            data=build_multipart(image_path, boundary),
            headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
        )
        response = urllib.request.urlopen(request, timeout=60)
        text = response.read().decode("utf-8")
        has_chinese_label = any(label in text for label in zh_labels)
        english_labels = set(config.get("labels", {}).get("zh", {}).keys())
        has_english_label = any(label in text for label in english_labels)
        ok = response.status == 200 and "最佳预测类别" in text and "置信度" in text and has_chinese_label and not has_english_label
        print(f"url=http://127.0.0.1:{port}/")
        print(f"status={response.status}")
        print(f"bytes={len(text.encode('utf-8'))}")
        print(f"contains_chinese_label={has_chinese_label}")
        print(f"contains_english_label={has_english_label}")
        print(f"contains_result={ok}")
        if not ok:
            raise SystemExit("前端接口验证失败。")
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    main()
