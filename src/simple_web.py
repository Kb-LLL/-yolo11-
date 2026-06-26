from __future__ import annotations

import base64
import cgi
import html
import socket
import tempfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from time import perf_counter
from typing import Any

from .utils import (
    class_display_names,
    inspect_dataset,
    load_config,
    names_from_model,
    prediction_reliability,
    resolve_path,
    topk_from_probs,
)


STYLE = """
:root {
  --leaf: #174c3c;
  --leaf-2: #236b4f;
  --sprout: #83b66a;
  --mint: #eef7ed;
  --paper: #fffdf6;
  --ink: #1d2520;
  --muted: #65706a;
  --line: rgba(23, 76, 60, .16);
}
* { box-sizing: border-box; }
body {
  margin: 0;
  background: linear-gradient(180deg, #eef7ed 0%, #fffdf6 48%, #f8fbf4 100%);
  color: var(--ink);
  font-family: "Microsoft YaHei", "PingFang SC", Arial, sans-serif;
}
.wrap { max-width: 1160px; margin: 0 auto; padding: 22px 18px 34px; }
.hero {
  background: linear-gradient(135deg, #174c3c 0%, #236b4f 58%, #6f9f5a 100%);
  border-radius: 8px;
  color: white;
  padding: 25px 28px;
  box-shadow: 0 18px 42px rgba(23, 76, 60, .18);
}
h1 { margin: 0 0 8px; font-size: clamp(28px, 4vw, 42px); line-height: 1.08; letter-spacing: 0; }
.hero p { margin: 0; color: rgba(255,255,255,.86); line-height: 1.7; font-size: 15px; }
.stats { display: flex; flex-wrap: wrap; gap: 10px; margin-top: 18px; }
.pill {
  border: 1px solid rgba(255,255,255,.24);
  background: rgba(255,255,255,.12);
  border-radius: 999px;
  min-height: 34px;
  padding: 6px 12px;
  display: inline-flex;
  align-items: center;
  white-space: nowrap;
  font-size: 13px;
}
.grid { display: grid; grid-template-columns: minmax(300px, 5fr) minmax(320px, 6fr); gap: 18px; margin-top: 18px; }
.panel {
  background: rgba(255, 253, 246, .94);
  border: 1px solid var(--line);
  border-radius: 8px;
  box-shadow: 0 14px 34px rgba(38, 69, 49, .10);
  padding: 17px;
}
.title { color: var(--leaf); font-size: 17px; font-weight: 760; margin: 0 0 12px; }
.upload {
  border: 1px dashed rgba(23, 76, 60, .35);
  background: #fbfff8;
  border-radius: 8px;
  min-height: 250px;
  padding: 18px;
}
input[type=file] {
  width: 100%;
  border: 1px solid var(--line);
  border-radius: 8px;
  background: white;
  padding: 12px;
  color: var(--ink);
}
button {
  margin-top: 14px;
  width: 100%;
  height: 44px;
  border: 0;
  border-radius: 8px;
  background: var(--leaf);
  color: white;
  font-size: 15px;
  font-weight: 700;
  cursor: pointer;
}
button:hover { background: var(--leaf-2); }
.preview {
  margin-top: 14px;
  width: 100%;
  max-height: 360px;
  object-fit: contain;
  border-radius: 8px;
  border: 1px solid var(--line);
  background: #f8fbf4;
}
.best {
  background: linear-gradient(135deg, rgba(238,247,237,.92), rgba(255,253,246,.95));
  border: 1px solid var(--line);
  border-radius: 8px;
  min-height: 146px;
  padding: 18px;
}
.label { color: var(--muted); font-size: 13px; margin-bottom: 8px; }
.name {
  color: var(--leaf);
  font-size: clamp(24px, 3vw, 34px);
  font-weight: 800;
  line-height: 1.1;
  overflow-wrap: anywhere;
  margin-bottom: 8px;
}
.meta { font-size: 14px; }
.empty { color: var(--muted); line-height: 1.7; font-size: 14px; }
.warning {
  background: #fff6df;
  border: 1px solid #ead39b;
  color: #7a4b10;
  border-radius: 8px;
  padding: 11px 12px;
  margin-top: 14px;
  line-height: 1.6;
}
table { width: 100%; border-collapse: collapse; margin-top: 14px; font-size: 14px; }
th, td { border-bottom: 1px solid var(--line); padding: 10px 8px; text-align: left; }
th { color: var(--leaf); font-weight: 760; }
.bar { display: grid; grid-template-columns: 130px 1fr 62px; align-items: center; gap: 10px; margin: 10px 0; }
.bar-name { color: var(--ink); overflow-wrap: anywhere; font-size: 13px; }
.track { height: 12px; border-radius: 999px; background: #e4edde; overflow: hidden; }
.fill { height: 100%; background: linear-gradient(90deg, var(--leaf), var(--sprout)); border-radius: 999px; }
.bar-num { color: var(--muted); font-size: 13px; text-align: right; }
.footer { color: var(--muted); font-size: 13px; margin-top: 14px; line-height: 1.7; }
@media (max-width: 760px) {
  .wrap { padding: 14px 10px 24px; }
  .hero { padding: 20px 18px; }
  .grid { grid-template-columns: 1fr; }
  .pill { width: 100%; justify-content: center; }
  .bar { grid-template-columns: 100px 1fr 55px; }
}
"""


def find_available_port(start_port: int, host: str = "127.0.0.1", attempts: int = 30) -> int:
    for port in range(start_port, start_port + attempts):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            try:
                sock.bind((host, port))
                return port
            except OSError:
                continue
    raise OSError(f"未找到可用端口: {start_port}-{start_port + attempts - 1}")


def import_yolo():
    try:
        from ultralytics import YOLO
    except ImportError as exc:
        raise RuntimeError("当前环境缺少 ultralytics，无法进行 YOLO 推理。") from exc
    return YOLO


def image_to_data_uri(path: Path) -> str:
    suffix = path.suffix.lower().lstrip(".") or "jpeg"
    mime = "jpeg" if suffix in {"jpg", "jpeg"} else suffix
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:image/{mime};base64,{encoded}"


def render_topk(rows: list[dict[str, Any]]) -> str:
    if not rows:
        return ""
    table_rows = "".join(
        "<tr>"
        f"<td>{row['rank']}</td>"
        f"<td>{html.escape(row['display_name'])}</td>"
        f"<td>{row['confidence_percent']:.2f}%</td>"
        "</tr>"
        for row in rows
    )
    bars = "".join(
        '<div class="bar">'
        f'<div class="bar-name">{html.escape(row["display_name"])}</div>'
        '<div class="track">'
        f'<div class="fill" style="width:{max(0, min(100, row["confidence_percent"])):.2f}%"></div>'
        "</div>"
        f'<div class="bar-num">{row["confidence_percent"]:.1f}%</div>'
        "</div>"
        for row in rows
    )
    return (
        "<table><thead><tr><th>排名</th><th>类别</th><th>置信度</th></tr></thead>"
        f"<tbody>{table_rows}</tbody></table>"
        f"<div style='margin-top:14px'>{bars}</div>"
    )


class SimpleHerbApp:
    def __init__(self, config_path: str, model_path: str | None):
        self.config = load_config(config_path)
        configured_model = self.config.get("model", {}).get("best_weights", "")
        self.model_path = resolve_path(model_path or configured_model)
        self.topk = int(self.config.get("predict", {}).get("topk", 5))
        self.predict_imgsz = int(self.config.get("predict", {}).get("imgsz", 224))
        self.min_confidence = float(self.config.get("predict", {}).get("min_confidence", 0.6))
        self.min_margin = float(self.config.get("predict", {}).get("min_margin", 0.15))
        self.display_names = class_display_names(self.config)
        self.summary = inspect_dataset(self.config)
        self._model = None

    @property
    def model_ready(self) -> bool:
        return self.model_path.exists()

    def load_model(self):
        if self._model is None:
            if not self.model_ready:
                raise FileNotFoundError(f"未找到模型权重: {self.model_path}")
            YOLO = import_yolo()
            self._model = YOLO(str(self.model_path))
        return self._model

    def predict_path(self, image_path: Path) -> tuple[list[dict[str, Any]], float]:
        model = self.load_model()
        started = perf_counter()
        result = model(str(image_path), imgsz=self.predict_imgsz, verbose=False)[0]
        elapsed_ms = (perf_counter() - started) * 1000
        return topk_from_probs(names_from_model(model), result.probs, self.topk, self.display_names), elapsed_ms

    def stats_html(self) -> str:
        train_count = sum(self.summary.splits.get("train", {}).values())
        val_count = sum(self.summary.splits.get("val", {}).values())
        test_count = sum(self.summary.splits.get("test", {}).values())
        status = "模型已就绪" if self.model_ready else "等待模型"
        return (
            '<div class="stats">'
            f'<span class="pill">类别 {len(self.summary.classes)}</span>'
            f'<span class="pill">训练集 {train_count}</span>'
            f'<span class="pill">验证集 {val_count}</span>'
            f'<span class="pill">测试集 {test_count}</span>'
            f'<span class="pill">{html.escape(status)}</span>'
            "</div>"
        )

    def render_page(
        self,
        rows: list[dict[str, Any]] | None = None,
        elapsed_ms: float | None = None,
        preview_uri: str | None = None,
        warning: str | None = None,
    ) -> bytes:
        rows = rows or []
        if rows:
            best = rows[0]
            reliability = prediction_reliability(rows, self.min_confidence, self.min_margin)
            if not reliability["is_reliable"]:
                reasons = "；".join(str(item) for item in reliability.get("reasons", []))
                reason_html = f'<div class="meta">原因：{html.escape(reasons)}</div>' if reasons else ""
                best_html = (
                    '<div class="best">'
                    '<div class="label">低可信结果</div>'
                    '<div class="name">无法可靠识别</div>'
                    '<div class="meta">可能不在当前40类药材库，候选结果仅供人工参考。</div>'
                    f'<div class="meta">候选1：{html.escape(best["display_name"])} · '
                    f'置信度 {best["confidence"]:.2%} · 前两名差距 {reliability["margin"]:.2%} · 推理耗时 {elapsed_ms:.1f} ms</div>'
                    f"{reason_html}"
                    "</div>"
                )
            else:
                best_html = (
                    '<div class="best">'
                    '<div class="label">最佳预测类别</div>'
                    f'<div class="name">{html.escape(best["display_name"])}</div>'
                    f'<div class="meta">置信度 {best["confidence"]:.2%} · 推理耗时 {elapsed_ms:.1f} ms</div>'
                    "</div>"
                )
        else:
            best_html = (
                '<div class="best">'
                '<div class="label">等待识别</div>'
                '<div class="empty">上传一张药材图片，系统会显示最可能类别、前K名置信度和推理耗时。</div>'
                "</div>"
            )

        preview_html = f'<img class="preview" src="{preview_uri}" alt="上传图片预览">' if preview_uri else ""
        warning_html = f'<div class="warning">{html.escape(warning)}</div>' if warning else ""
        ready_warning = ""
        if not self.model_ready:
            ready_warning = f'<div class="warning">未找到模型权重：{html.escape(str(self.model_path))}</div>'

        page = f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>草本药材图像分类检测系统</title>
  <style>{STYLE}</style>
</head>
<body>
  <main class="wrap">
    <section class="hero">
      <h1>草本药材图像分类检测系统</h1>
      <p>基于 YOLO 分类模型，对上传的草本药材图像进行识别，输出最可能类别、前K名置信度和推理耗时。</p>
      {self.stats_html()}
    </section>
    {ready_warning}
    {warning_html}
    <section class="grid">
      <div class="panel">
        <div class="title">上传图片</div>
        <form class="upload" method="post" action="/predict" enctype="multipart/form-data">
          <input type="file" name="image" accept="image/*" required>
          <button type="submit">开始识别</button>
          {preview_html}
        </form>
        <div class="footer">当前运行环境：yolov26 · 无 Gradio 时自动启用标准库网页前端。</div>
      </div>
      <div class="panel">
        <div class="title">识别结果</div>
        {best_html}
        {render_topk(rows)}
      </div>
    </section>
  </main>
</body>
</html>"""
        return page.encode("utf-8")


def make_handler(app_state: SimpleHerbApp):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            self.respond(app_state.render_page())

        def do_POST(self) -> None:
            if self.path != "/predict":
                self.send_error(404)
                return
            try:
                form = cgi.FieldStorage(
                    fp=self.rfile,
                    headers=self.headers,
                    environ={"REQUEST_METHOD": "POST", "CONTENT_TYPE": self.headers.get("Content-Type", "")},
                )
                field = form["image"] if "image" in form else None
                if field is None or not getattr(field, "file", None):
                    raise ValueError("没有收到上传图片。")

                suffix = Path(getattr(field, "filename", "upload.jpg")).suffix or ".jpg"
                upload_dir = Path("outputs/uploads").resolve()
                upload_dir.mkdir(parents=True, exist_ok=True)
                with tempfile.NamedTemporaryFile(delete=False, suffix=suffix, dir=upload_dir) as tmp:
                    tmp.write(field.file.read())
                    image_path = Path(tmp.name)

                rows, elapsed_ms = app_state.predict_path(image_path)
                self.respond(app_state.render_page(rows=rows, elapsed_ms=elapsed_ms, preview_uri=image_to_data_uri(image_path)))
            except Exception as exc:
                self.respond(app_state.render_page(warning=str(exc)))

        def respond(self, body: bytes) -> None:
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, fmt: str, *args) -> None:
            print(f"{self.address_string()} - {fmt % args}")

    return Handler


def serve(config_path: str, model_path: str | None, host: str, port: int) -> None:
    app_state = SimpleHerbApp(config_path, model_path)
    chosen_port = find_available_port(port, host=host)
    server = ThreadingHTTPServer((host, chosen_port), make_handler(app_state))
    print(f"Gradio 未安装，已启动备用网页前端: http://{host}:{chosen_port}")
    print("安装 Gradio 后会自动使用 Gradio 版本: python -m pip install \"gradio>=4.0.0\"")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("服务已停止")
    finally:
        server.server_close()
