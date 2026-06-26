from __future__ import annotations

import argparse
import html
import socket
from pathlib import Path
from time import perf_counter
from typing import Any

try:
    import gradio as gr
    import pandas as pd
except ImportError:
    gr = None
    pd = None

from src.utils import (
    class_display_names,
    inspect_dataset,
    list_images,
    load_config,
    names_from_model,
    prediction_reliability,
    resolve_path,
    topk_from_probs,
)


CSS = """
:root {
  --leaf: #174c3c;
  --leaf-2: #236b4f;
  --sprout: #82b366;
  --mint: #eef7ed;
  --paper: #fffdf6;
  --ink: #1d2520;
  --muted: #65706a;
  --line: rgba(23, 76, 60, 0.16);
}

body,
.gradio-container {
  background:
    linear-gradient(180deg, rgba(238, 247, 237, 0.95), rgba(255, 253, 246, 0.98) 42%, #f8fbf4 100%);
  color: var(--ink);
  font-family: "Inter", "Microsoft YaHei", "PingFang SC", system-ui, sans-serif;
}

.gradio-container {
  max-width: 1180px !important;
  margin: 0 auto !important;
  padding: 22px 18px 30px !important;
}

#topbar {
  background: linear-gradient(135deg, #174c3c 0%, #236b4f 58%, #6f9f5a 100%);
  border: 1px solid rgba(255, 255, 255, 0.18);
  border-radius: 8px;
  color: white;
  padding: 24px 26px;
  box-shadow: 0 18px 42px rgba(23, 76, 60, 0.18);
}

#topbar h1 {
  color: white;
  font-size: clamp(28px, 4vw, 42px);
  line-height: 1.08;
  margin: 0 0 8px 0;
  letter-spacing: 0;
}

#topbar p {
  color: rgba(255, 255, 255, 0.86);
  font-size: 15px;
  line-height: 1.7;
  margin: 0;
}

.stat-row {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-top: 18px;
}

.stat-pill {
  background: rgba(255, 255, 255, 0.12);
  border: 1px solid rgba(255, 255, 255, 0.24);
  border-radius: 999px;
  color: white;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  min-height: 34px;
  padding: 6px 12px;
  font-size: 13px;
  white-space: nowrap;
}

.panel {
  background: rgba(255, 253, 246, 0.92);
  border: 1px solid var(--line);
  border-radius: 8px;
  box-shadow: 0 14px 34px rgba(38, 69, 49, 0.10);
  padding: 16px;
}

.section-title {
  color: var(--leaf);
  font-size: 17px;
  font-weight: 760;
  margin: 0 0 10px;
}

#best-card {
  background: linear-gradient(135deg, rgba(238, 247, 237, 0.92), rgba(255, 253, 246, 0.95));
  border: 1px solid var(--line);
  border-radius: 8px;
  padding: 18px;
  min-height: 148px;
}

.best-label {
  color: var(--muted);
  font-size: 13px;
  margin-bottom: 8px;
}

.best-name {
  color: var(--leaf);
  font-size: clamp(24px, 3vw, 34px);
  font-weight: 800;
  line-height: 1.1;
  margin-bottom: 8px;
  overflow-wrap: anywhere;
}

.best-meta {
  color: var(--ink);
  font-size: 14px;
}

.best-reason {
  color: #7a4b10;
  background: rgba(255, 246, 223, 0.78);
  border: 1px solid #ead39b;
  border-radius: 8px;
  font-size: 13px;
  line-height: 1.5;
  margin-top: 10px;
  padding: 8px 10px;
}

.empty-state {
  color: var(--muted);
  font-size: 14px;
  line-height: 1.7;
}

.warning {
  color: #7a4b10;
  background: #fff6df;
  border: 1px solid #ead39b;
  border-radius: 8px;
  padding: 10px 12px;
  font-size: 14px;
  line-height: 1.6;
}

.gr-button-primary {
  background: var(--leaf) !important;
  border-color: var(--leaf) !important;
}

.gr-button-primary:hover {
  background: var(--leaf-2) !important;
  border-color: var(--leaf-2) !important;
}

button,
.gr-button {
  border-radius: 8px !important;
}

.gradio-container .block,
.gradio-container .form {
  border-radius: 8px !important;
}

#examples .gallery {
  border-radius: 8px;
}

footer {
  display: none !important;
}

@media (max-width: 760px) {
  .gradio-container {
    padding: 14px 10px 22px !important;
  }

  #topbar {
    padding: 20px 18px;
  }

  .stat-pill {
    width: 100%;
    justify-content: center;
  }
}
"""


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="草本药材 YOLO 分类检测系统网页前端")
    parser.add_argument("--config", default="configs/default.yaml", help="配置文件路径")
    parser.add_argument("--model", default=None, help="模型权重路径")
    parser.add_argument("--host", default="127.0.0.1", help="服务地址")
    parser.add_argument("--port", type=int, default=7860, help="服务端口")
    parser.add_argument("--share", action="store_true", help="是否创建 Gradio 分享链接")
    return parser.parse_args()


def find_available_port(start_port: int, attempts: int = 30) -> int:
    for port in range(start_port, start_port + attempts):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(0.2)
            try:
                sock.bind(("127.0.0.1", port))
                return port
            except OSError:
                continue
    raise OSError(f"未找到可用端口: {start_port}-{start_port + attempts - 1}")


def import_yolo():
    try:
        from ultralytics import YOLO
    except ImportError:
        return None
    return YOLO


def model_status(model_path: Path) -> tuple[bool, str]:
    if not model_path.exists():
        return False, f"未找到模型权重: {model_path}"
    if import_yolo() is None:
        return False, "当前环境未安装 ultralytics，请执行 pip install -r requirements.txt"
    return True, f"模型已就绪: {model_path.name}"


def build_best_html(
    class_name: str | None,
    confidence: float | None,
    elapsed_ms: float | None,
    warning: str = "",
    reliability: dict[str, Any] | None = None,
) -> str:
    if warning:
        return f'<div class="warning">{html.escape(warning)}</div>'
    if not class_name:
        return (
            '<div id="best-card">'
            '<div class="best-label">等待识别</div>'
            '<div class="empty-state">上传一张药材图片，系统会在这里显示最可能的类别、置信度和推理耗时。</div>'
            "</div>"
        )
    if reliability and not reliability.get("is_reliable", True):
        reasons = "；".join(str(item) for item in reliability.get("reasons", []))
        reason_html = f'<div class="best-reason">原因：{html.escape(reasons)}</div>' if reasons else ""
        margin = float(reliability.get("margin", 0.0))
        return (
            '<div id="best-card">'
            '<div class="best-label">低可信结果</div>'
            '<div class="best-name">无法可靠识别</div>'
            '<div class="best-meta">可能不在当前40类药材库，候选结果仅供人工参考。</div>'
            f'<div class="best-meta">候选1：{html.escape(class_name)} · '
            f'置信度 {confidence:.2%} · 前两名差距 {margin:.2%} · 推理耗时 {elapsed_ms:.1f} ms</div>'
            f"{reason_html}"
            "</div>"
        )
    return (
        '<div id="best-card">'
        '<div class="best-label">最佳预测类别</div>'
        f'<div class="best-name">{html.escape(class_name)}</div>'
        f'<div class="best-meta">置信度 {confidence:.2%} · 推理耗时 {elapsed_ms:.1f} ms</div>'
        "</div>"
    )


def rows_to_dataframe(rows: list[dict[str, Any]]) -> pd.DataFrame:
    if pd is None:
        raise RuntimeError("缺少 pandas，无法构建 Gradio 表格。")
    return pd.DataFrame(
        [
            {
                "排名": row["rank"],
                "类别": row["display_name"],
                "置信度": f"{row['confidence_percent']:.2f}%",
            }
            for row in rows
        ]
    )


def rows_to_bar_data(rows: list[dict[str, Any]]) -> pd.DataFrame:
    if pd is None:
        raise RuntimeError("缺少 pandas，无法构建 Gradio 图表。")
    return pd.DataFrame(
        {
            "类别": [row["display_name"] for row in rows],
            "置信度": [row["confidence_percent"] for row in rows],
        }
    )


class HerbClassifierApp:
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
        self.ready, self.status = model_status(self.model_path)
        self._model = None

    def load_model(self):
        if self._model is not None:
            return self._model
        YOLO = import_yolo()
        if YOLO is None:
            raise RuntimeError("当前环境未安装 ultralytics，请执行 pip install -r requirements.txt")
        if not self.model_path.exists():
            raise FileNotFoundError(f"未找到模型权重: {self.model_path}")
        self._model = YOLO(str(self.model_path))
        return self._model

    def dataset_stats_html(self) -> str:
        train_count = sum(self.summary.splits.get("train", {}).values())
        val_count = sum(self.summary.splits.get("val", {}).values())
        test_count = sum(self.summary.splits.get("test", {}).values())
        status_text = "模型已就绪" if self.ready else "等待模型"
        return (
            '<div class="stat-row">'
            f'<span class="stat-pill">类别 {len(self.summary.classes)}</span>'
            f'<span class="stat-pill">训练集 {train_count}</span>'
            f'<span class="stat-pill">验证集 {val_count}</span>'
            f'<span class="stat-pill">测试集 {test_count}</span>'
            f'<span class="stat-pill">{html.escape(status_text)}</span>'
            "</div>"
        )

    def example_images(self, limit: int = 8) -> list[str]:
        test_dir = self.summary.root / self.config.get("data", {}).get("test", "test")
        images = list_images(test_dir)[:limit]
        return [str(path) for path in images]

    def predict(self, image: Any):
        if image is None:
            return (
                build_best_html(None, None, None),
                pd.DataFrame(columns=["排名", "类别", "置信度"]),
                pd.DataFrame({"类别": [], "置信度": []}),
                "请先上传图片。",
            )
        try:
            model = self.load_model()
            started = perf_counter()
            result = model(image, imgsz=self.predict_imgsz, verbose=False)[0]
            elapsed_ms = (perf_counter() - started) * 1000
            rows = topk_from_probs(names_from_model(model), result.probs, self.topk, self.display_names)
            best = rows[0]
            reliability = prediction_reliability(rows, self.min_confidence, self.min_margin)
            status = "识别完成。" if reliability["is_reliable"] else "识别完成，但当前结果可信度不足。"
            return (
                build_best_html(best["display_name"], best["confidence"], elapsed_ms, reliability=reliability),
                rows_to_dataframe(rows),
                rows_to_bar_data(rows),
                status,
            )
        except Exception as exc:
            message = str(exc)
            return (
                build_best_html(None, None, None, warning=message),
                pd.DataFrame(columns=["排名", "类别", "置信度"]),
                pd.DataFrame({"类别": [], "置信度": []}),
                message,
            )


def build_demo(app_state: HerbClassifierApp) -> gr.Blocks:
    if gr is None:
        raise RuntimeError("当前环境未安装 Gradio。")
    with gr.Blocks(title="草本药材图像分类检测系统") as demo:
        gr.HTML(
            f"""
            <div id="topbar">
              <h1>草本药材图像分类检测系统</h1>
              <p>基于 YOLO 分类模型，对上传的草本药材图像进行识别，输出最可能类别、前K名置信度和推理耗时。</p>
              {app_state.dataset_stats_html()}
            </div>
            """
        )

        if not app_state.ready:
            gr.HTML(f'<div class="warning">{html.escape(app_state.status)}</div>')

        with gr.Row(equal_height=False):
            with gr.Column(scale=5, min_width=320):
                with gr.Group(elem_classes="panel"):
                    gr.HTML('<div class="section-title">上传图片</div>')
                    image_input = gr.Image(type="filepath", label="药材图片", height=430)
                    with gr.Row():
                        predict_button = gr.Button("开始识别", variant="primary")
                        clear_button = gr.Button("清空")
                    status_text = gr.Textbox(label="运行状态", value=app_state.status, interactive=False)

            with gr.Column(scale=6, min_width=340):
                with gr.Group(elem_classes="panel"):
                    gr.HTML('<div class="section-title">识别结果</div>')
                    best_html = gr.HTML(build_best_html(None, None, None))
                    topk_table = gr.Dataframe(
                        headers=["排名", "类别", "置信度"],
                        datatype=["number", "str", "str"],
                        label="前K名预测",
                        interactive=False,
                    )
                    bar_plot = gr.BarPlot(
                        x="置信度",
                        y="类别",
                        title="前K名置信度",
                        tooltip=["类别", "置信度"],
                        x_lim=[0, 100],
                        height=260,
                    )

        examples = app_state.example_images()
        if examples:
            with gr.Group(elem_classes="panel", elem_id="examples"):
                gr.HTML('<div class="section-title">测试集示例</div>')
                gr.Examples(
                    examples=examples,
                    inputs=image_input,
                    outputs=[best_html, topk_table, bar_plot, status_text],
                    fn=app_state.predict,
                    cache_examples=False,
                )

        predict_button.click(
            fn=app_state.predict,
            inputs=image_input,
            outputs=[best_html, topk_table, bar_plot, status_text],
        )
        clear_button.click(
            fn=lambda: (
                None,
                build_best_html(None, None, None),
                pd.DataFrame(columns=["排名", "类别", "置信度"]),
                pd.DataFrame({"类别": [], "置信度": []}),
                app_state.status,
            ),
            inputs=None,
            outputs=[image_input, best_html, topk_table, bar_plot, status_text],
        )

    return demo


def main() -> None:
    args = parse_args()
    if gr is None:
        from src.simple_web import serve

        serve(args.config, args.model, args.host, args.port)
        return

    app_state = HerbClassifierApp(args.config, args.model)
    demo = build_demo(app_state)
    port = find_available_port(args.port)
    if port != args.port:
        print(f"端口 {args.port} 不可用，已自动切换到 {port}")
    demo.launch(
        server_name=args.host,
        server_port=port,
        share=args.share,
        theme=gr.themes.Soft(primary_hue="green"),
        css=CSS,
    )


if __name__ == "__main__":
    main()
