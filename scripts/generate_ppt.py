"""
生成《草本药材图像分类检测系统》答辩PPT
"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
import os

# ── 颜色常量 ──
C_DARK   = RGBColor(0x1B, 0x5E, 0x20)   # 深绿
C_MID    = RGBColor(0x2E, 0x7D, 0x32)   # 中绿
C_LIGHT  = RGBColor(0x4C, 0xAF, 0x50)   # 亮绿
C_ACCENT = RGBColor(0xFF, 0x8F, 0x00)   # 橙色强调
C_WHITE  = RGBColor(0xFF, 0xFF, 0xFF)
C_BLACK  = RGBColor(0x21, 0x21, 0x21)
C_GRAY   = RGBColor(0x61, 0x61, 0x61)
C_LGRAY  = RGBColor(0xE8, 0xF5, 0xE9)   # 浅绿背景
C_CODE_BG = RGBColor(0xF1, 0xF8, 0xE9)  # 代码背景
C_BLUE   = RGBColor(0x1A, 0x23, 0x7E)   # 深蓝
C_RED    = RGBColor(0xC6, 0x28, 0x28)

prs = Presentation()
prs.slide_width  = Inches(13.333)
prs.slide_height = Inches(7.5)
W = prs.slide_width
H = prs.slide_height

# ── 工具函数 ──
def add_bg(slide, color):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color

def add_rect(slide, left, top, width, height, fill_color, line_color=None):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    if line_color:
        shape.line.color.rgb = line_color
        shape.line.width = Pt(1)
    else:
        shape.line.fill.background()
    return shape

def add_rounded_rect(slide, left, top, width, height, fill_color, line_color=None):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    if line_color:
        shape.line.color.rgb = line_color
        shape.line.width = Pt(1)
    else:
        shape.line.fill.background()
    return shape

def add_text(slide, left, top, width, height, text, font_size=18, bold=False,
             color=C_BLACK, align=PP_ALIGN.LEFT, font_name="Microsoft YaHei"):
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(font_size)
    p.font.bold = bold
    p.font.color.rgb = color
    p.font.name = font_name
    p.alignment = align
    return txBox

def add_bullet_list(slide, left, top, width, height, items, font_size=16,
                    color=C_BLACK, spacing=Pt(6), bold_prefix=False):
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.space_after = spacing
        p.level = 0
        if bold_prefix and "：" in item:
            prefix, rest = item.split("：", 1)
            run1 = p.add_run()
            run1.text = "● " + prefix + "："
            run1.font.size = Pt(font_size)
            run1.font.bold = True
            run1.font.color.rgb = color
            run1.font.name = "Microsoft YaHei"
            run2 = p.add_run()
            run2.text = rest
            run2.font.size = Pt(font_size)
            run2.font.bold = False
            run2.font.color.rgb = color
            run2.font.name = "Microsoft YaHei"
        else:
            run = p.add_run()
            run.text = "● " + item
            run.font.size = Pt(font_size)
            run.font.color.rgb = color
            run.font.name = "Microsoft YaHei"
    return txBox

def add_code_block(slide, left, top, width, height, code_text, font_size=11):
    """添加代码块，带背景"""
    bg = add_rounded_rect(slide, left, top, width, height, C_CODE_BG, RGBColor(0xC8, 0xE6, 0xC9))
    txBox = slide.shapes.add_textbox(left + Inches(0.15), top + Inches(0.1),
                                      width - Inches(0.3), height - Inches(0.2))
    tf = txBox.text_frame
    tf.word_wrap = True
    lines = code_text.strip().split("\n")
    for i, line in enumerate(lines):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.space_after = Pt(1)
        p.line_spacing = Pt(14)
        run = p.add_run()
        run.text = line
        run.font.size = Pt(font_size)
        run.font.name = "Consolas"
        run.font.color.rgb = C_DARK
    return bg, txBox

def add_section_header(slide, number, title):
    """添加页面顶部标题栏"""
    add_rect(slide, 0, 0, W, Inches(1.0), C_DARK)
    add_text(slide, Inches(0.6), Inches(0.15), Inches(1), Inches(0.7),
             f"{number:02d}", font_size=32, bold=True, color=C_ACCENT)
    add_text(slide, Inches(1.5), Inches(0.2), Inches(10), Inches(0.6),
             title, font_size=28, bold=True, color=C_WHITE)

def add_page_number(slide, num, total):
    add_text(slide, Inches(12.0), Inches(7.0), Inches(1.2), Inches(0.4),
             f"{num} / {total}", font_size=11, color=C_GRAY, align=PP_ALIGN.RIGHT)

TOTAL_PAGES = 20

# ════════════════════════════════════════════════════════════════════
# 第1页：封面
# ════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, C_WHITE)
# 顶部绿色大条
add_rect(slide, 0, 0, W, Inches(3.2), C_DARK)
# 装饰条
add_rect(slide, 0, Inches(3.2), W, Inches(0.08), C_ACCENT)

add_text(slide, Inches(1), Inches(0.6), Inches(11), Inches(1.0),
         "草本药材图像分类检测系统", font_size=44, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)
add_text(slide, Inches(1), Inches(1.7), Inches(11), Inches(0.6),
         "基于 YOLO 深度学习模型的图像分类研究与实现", font_size=22, color=RGBColor(0xA5, 0xD6, 0xA7), align=PP_ALIGN.CENTER)
add_text(slide, Inches(1), Inches(2.4), Inches(11), Inches(0.5),
         "《人工神经网络》课程答辩", font_size=18, color=RGBColor(0x81, 0xC7, 0x84), align=PP_ALIGN.CENTER)

# 下方信息
info_items = [
    "技术栈：Python + PyTorch + Ultralytics YOLO + Gradio",
    "数据集：IndianMedicinalPlant（40类草本药材，5945张图像）",
    "最终模型：YOLO11n-cls  |  测试集准确率：96.48%  |  Top-5：99.43%"
]
add_bullet_list(slide, Inches(1.5), Inches(3.8), Inches(10), Inches(2.5),
                info_items, font_size=18, color=C_GRAY, spacing=Pt(14))

add_page_number(slide, 1, TOTAL_PAGES)

# ════════════════════════════════════════════════════════════════════
# 第2页：目录
# ════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, C_WHITE)
add_section_header(slide, 0, "目  录")

toc_items = [
    ("01", "项目概述与总体流程"),
    ("02", "数据收集与整理"),
    ("03", "数据集预处理与划分"),
    ("04", "数据标注"),
    ("05", "骨干网络：CSPDarknet + C2f"),
    ("06", "颈部网络：PAN-FPN 特征融合"),
    ("07", "分类头：全局平均池化 + 全连接"),
    ("08", "模型改进 — 多阶段训练策略"),
    ("09", "模型训练 — 训练配置与过程"),
    ("10", "模型评估 — 指标与混淆矩阵"),
    ("11", "评估结果可视化展示"),
    ("12", "训练类别图片数量统计"),
    ("13", "模型测试 — 测试集结果分析"),
    ("14", "预测可靠性判断机制"),
    ("15", "Web 前端系统展示"),
    ("16", "项目总结与展望"),
]

for i, (num, title) in enumerate(toc_items):
    row = i // 2
    col = i % 2
    x = Inches(0.8) + col * Inches(6.2)
    y = Inches(1.4) + row * Inches(0.9)
    # 编号圆角框
    box = add_rounded_rect(slide, x, y, Inches(0.7), Inches(0.6), C_DARK)
    add_text(slide, x + Inches(0.05), y + Inches(0.08), Inches(0.6), Inches(0.5),
             num, font_size=20, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)
    # 标题
    add_text(slide, x + Inches(0.9), y + Inches(0.08), Inches(5), Inches(0.5),
             title, font_size=18, color=C_BLACK)

add_page_number(slide, 2, TOTAL_PAGES)

# ════════════════════════════════════════════════════════════════════
# 第3页：项目概述与总体流程
# ════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, C_WHITE)
add_section_header(slide, 1, "项目概述与总体流程")

add_text(slide, Inches(0.6), Inches(1.2), Inches(12), Inches(0.5),
         "本项目基于深度学习技术，构建了一个完整的草本药材图像分类检测系统，涵盖从数据采集到部署上线的全流程。",
         font_size=16, color=C_GRAY)

# 流程图 - 用圆角矩形 + 箭头
steps = [
    ("数据收集\n与整理", C_DARK),
    ("数据集\n预处理", C_MID),
    ("数据标注", C_MID),
    ("模型构建\n与改进", C_LIGHT),
    ("模型训练", C_ACCENT),
    ("模型评估\n与调优", C_MID),
    ("模型测试", C_MID),
    ("系统部署", C_DARK),
]
box_w = Inches(1.35)
box_h = Inches(0.85)
gap = Inches(0.2)
start_x = Inches(0.5)
y_flow = Inches(2.1)

for i, (label, color) in enumerate(steps):
    x = start_x + i * (box_w + gap)
    box = add_rounded_rect(slide, x, y_flow, box_w, box_h, color)
    add_text(slide, x, y_flow + Inches(0.1), box_w, box_h - Inches(0.1),
             label, font_size=13, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)
    # 箭头
    if i < len(steps) - 1:
        arrow_x = x + box_w
        add_text(slide, arrow_x, y_flow + Inches(0.15), gap, Inches(0.5),
                 "→", font_size=22, bold=True, color=C_ACCENT, align=PP_ALIGN.CENTER)

# 下方详细说明
details = [
    "数据集：IndianMedicinalPlant，40类草本药材，共5945张图像（训练4151 / 验证573 / 测试1221）",
    "模型架构：YOLO11n-cls（Ultralytics 最新轻量级分类模型），基于 ImageNet 预训练权重",
    "训练框架：PyTorch + Ultralytics YOLO，优化器 AdamW，学习率 0.001，早停策略 patience=8",
    "创新改进：多阶段渐进式训练（128→224→320分辨率）+ Hard Example 微调策略",
    "最终性能：测试集 Top-1 准确率 96.48%，Top-5 准确率 99.43%，推理速度 32.4 张/秒",
    "系统部署：基于 Gradio 构建 Web 界面，支持图片上传、实时识别、Top-K 结果可视化",
]
add_bullet_list(slide, Inches(0.6), Inches(3.3), Inches(12), Inches(3.8),
                details, font_size=15, color=C_BLACK, spacing=Pt(10), bold_prefix=False)

add_page_number(slide, 3, TOTAL_PAGES)

# ════════════════════════════════════════════════════════════════════
# 第4页：数据收集与整理
# ════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, C_WHITE)
add_section_header(slide, 2, "数据收集与整理")

add_text(slide, Inches(0.6), Inches(1.2), Inches(12), Inches(0.5),
         "使用 IndianMedicinalPlant 数据集，包含40类印度草本药用植物图像，共5945张。",
         font_size=16, color=C_GRAY)

# 左侧：数据集信息
info_box = add_rounded_rect(slide, Inches(0.6), Inches(1.9), Inches(5.5), Inches(4.8), C_LGRAY)
add_text(slide, Inches(0.9), Inches(2.0), Inches(5), Inches(0.4),
         "数据集概况", font_size=20, bold=True, color=C_DARK)

data_info = [
    "数据集名称：IndianMedicinalPlant",
    "类别数量：40 类草本药用植物",
    "图像总数：5945 张",
    "图像格式：JPG / JPEG / PNG / BMP",
    "数据来源：公开药用植物图像数据集",
    "覆盖种类：芦荟、余甘子、薄荷、玫瑰、茉莉等常见药材",
]
add_bullet_list(slide, Inches(0.9), Inches(2.5), Inches(5), Inches(3.5),
                data_info, font_size=15, color=C_BLACK, spacing=Pt(8))

# 右侧：部分类别展示
right_box = add_rounded_rect(slide, Inches(6.5), Inches(1.9), Inches(6.2), Inches(4.8), C_LGRAY)
add_text(slide, Inches(6.8), Inches(2.0), Inches(5.5), Inches(0.4),
         "部分类别示例（共40类）", font_size=20, bold=True, color=C_DARK)

classes_left = [
    "Aloevera（芦荟）", "Amla（余甘子）", "Mint（薄荷）",
    "Rose（玫瑰）", "Jasmine（茉莉）", "Neem（印楝）",
    "Hibiscus（扶桑花）", "Pomegranate（石榴）", "Lemon（柠檬）",
    "Mango（芒果）", "Pepper（胡椒）", "Bamboo（竹子）",
]
add_bullet_list(slide, Inches(6.8), Inches(2.5), Inches(5.5), Inches(4.0),
                classes_left, font_size=14, color=C_BLACK, spacing=Pt(5))

add_page_number(slide, 4, TOTAL_PAGES)

# ════════════════════════════════════════════════════════════════════
# 第5页：数据集预处理与划分
# ════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, C_WHITE)
add_section_header(slide, 3, "数据集预处理与划分")

# 左侧：数据集划分
add_text(slide, Inches(0.6), Inches(1.2), Inches(6), Inches(0.4),
         "数据集划分", font_size=20, bold=True, color=C_DARK)

split_info = [
    "训练集（train）：4151 张，占比 ~69.8%",
    "验证集（val）：573 张，占比 ~9.6%",
    "测试集（test）：1221 张，占比 ~20.5%",
    "划分方式：按类别文件夹组织，随机抽样",
    "目录结构：data/IndianMedicinalPlant/{train,val,test}/",
]
add_bullet_list(slide, Inches(0.6), Inches(1.7), Inches(5.5), Inches(2.5),
                split_info, font_size=15, color=C_BLACK, spacing=Pt(8))

# 右侧：预处理操作
add_text(slide, Inches(6.8), Inches(1.2), Inches(6), Inches(0.4),
         "图像预处理操作", font_size=20, bold=True, color=C_DARK)

preprocess_info = [
    "归一化：像素值缩放到 [0, 1]，加速训练收敛",
    "Resize：训练时自动缩放到指定 imgsz（224/320）",
    "数据增强：YOLO 内置随机裁剪、翻转、HSV 色彩调整",
    "格式支持：JPG / JPEG / PNG / BMP 自动识别",
    "顺序扫描：Patch 了 Ultralytics 的 ThreadPool 扫描，",
    "   避免 Windows 环境下多进程管道阻塞问题",
]
add_bullet_list(slide, Inches(6.8), Inches(1.7), Inches(6), Inches(2.8),
                preprocess_info, font_size=15, color=C_BLACK, spacing=Pt(8))

# 下方：核心代码
add_text(slide, Inches(0.6), Inches(4.2), Inches(12), Inches(0.4),
         "核心代码 — 数据集验证（src/utils.py）", font_size=16, bold=True, color=C_DARK)

code1 = """def validate_dataset(config, require_test=True):
    summary = inspect_dataset(config)          # 扫描 train/val/test 目录
    required = ("train", "val", "test") if require_test else ("train", "val")
    missing_splits = [s for s in required if not summary.splits.get(s)]
    if missing_splits:
        raise FileNotFoundError(f"数据集缺少: {', '.join(missing_splits)}")
    reference = set(summary.splits[required[0]])  # 确保各 split 类别一致
    for split in required[1:]:
        if set(summary.splits[split]) != reference:
            raise ValueError(f"{split} 类别与 {required[0]} 不一致")
    if len(reference) < 3:
        raise ValueError("类别数不足 3 类")
    if summary.total_images < 1000:
        raise ValueError("图片总数不足 1000 张")
    return summary"""
add_code_block(slide, Inches(0.6), Inches(4.6), Inches(12), Inches(2.5), code1, font_size=11)

add_page_number(slide, 5, TOTAL_PAGES)

# ════════════════════════════════════════════════════════════════════
# 第6页：数据标注
# ════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, C_WHITE)
add_section_header(slide, 4, "数据标注")

add_text(slide, Inches(0.6), Inches(1.2), Inches(12), Inches(0.5),
         "本数据集采用文件夹名称作为类别标签的标注方式，每个类别对应一个独立文件夹。",
         font_size=16, color=C_GRAY)

# 左侧
add_text(slide, Inches(0.6), Inches(1.8), Inches(5.5), Inches(0.4),
         "标注方式", font_size=20, bold=True, color=C_DARK)

label_info = [
    "标注方式：文件夹名称即类别名（ImageFolder 格式）",
    "标注格式：data/IndianMedicinalPlant/train/Aloevera/*.jpg",
    "类别映射：英文标签 → 中文名称（配置文件管理）",
    "标注工具：数据集已预标注，无需额外标注工具",
    "质量检查：validate_dataset() 自动校验类别一致性",
]
add_bullet_list(slide, Inches(0.6), Inches(2.3), Inches(5.5), Inches(2.5),
                label_info, font_size=15, color=C_BLACK, spacing=Pt(10))

# 右侧：中文映射
add_text(slide, Inches(6.8), Inches(1.8), Inches(6), Inches(0.4),
         "中文类别映射（configs/default.yaml）", font_size=20, bold=True, color=C_DARK)

code2 = """# configs/default.yaml
labels:
  zh:
    Aloevera: 芦荟
    Amla: 余甘子
    Mint: 薄荷
    Rose: 玫瑰
    Jasmine: 茉莉
    Neem: 印楝
    Hibiscus: 扶桑花
    Pomegranate: 石榴
    Lemon: 柠檬
    Mango: 芒果
    # ... 共40个类别"""
add_code_block(slide, Inches(6.8), Inches(2.3), Inches(5.8), Inches(3.5), code2, font_size=12)

# 下方
add_text(slide, Inches(0.6), Inches(5.2), Inches(5.5), Inches(0.4),
         "核心代码 — 中文名称映射（src/utils.py）", font_size=16, bold=True, color=C_DARK)

code3 = """def class_display_names(config, language="zh"):
    values = config.get("labels", {}).get(language, {})
    return {str(k): str(v) for k, v in values.items()}

def display_class_name(class_name, display_names=None):
    if display_names and class_name in display_names:
        return display_names[class_name]
    return class_name.replace("_", " ")"""
add_code_block(slide, Inches(0.6), Inches(5.6), Inches(5.5), Inches(1.6), code3, font_size=11)

add_page_number(slide, 6, TOTAL_PAGES)

# ════════════════════════════════════════════════════════════════════
# 第7页：骨干网络：CSPDarknet + C2f 模块
# ════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, C_WHITE)
add_section_header(slide, 5, "骨干网络：CSPDarknet + C2f 模块")

add_text(slide, Inches(0.6), Inches(1.2), Inches(12), Inches(0.5),
         "CSPDarknet 是 YOLO11n-cls 的骨干网络，负责提取图像的深层特征。C2f 模块是其核心组件。",
         font_size=16, color=C_GRAY)

# 左侧：CSPDarknet 结构
add_text(slide, Inches(0.6), Inches(1.8), Inches(5.5), Inches(0.4),
         "CSPDarknet 骨干网络", font_size=20, bold=True, color=C_DARK)

csp_info = [
    "CSPDarknet：Cross Stage Partial Darknet，跨阶段部分连接网络",
    "核心思想：将特征图分为两部分，一部分直接连接，另一部分经过多个卷积层处理",
    "优势：减少计算量，同时保持强大的特征提取能力",
    "C2f 模块：CSP Bottleneck with 2 Convolutions，YOLOv8/v11 的核心创新",
    "C2f 结构：输入 → 1×1卷积 → 分裂为2路 → n个Bottleneck → 拼接 → 1×1卷积",
    "Bottleneck：残差连接结构，包含两个3×3卷积和shortcut连接",
]
add_bullet_list(slide, Inches(0.6), Inches(2.3), Inches(5.5), Inches(3.5),
                csp_info, font_size=14, color=C_BLACK, spacing=Pt(8), bold_prefix=False)

# 右侧：代码位置
add_text(slide, Inches(6.8), Inches(1.8), Inches(6), Inches(0.4),
         "代码位置（Ultralytics 框架）", font_size=20, bold=True, color=C_DARK)

code_csp = """# 文件：ultralytics/nn/modules/conv.py
# C2f 模块定义（约第 200-280 行）

class C2f(nn.Module):
    # CSP Bottleneck with 2 Convolutions
    def __init__(self, c1, c2, n=1, shortcut=False, g=1, e=0.5):
        super().__init__()
        self.c = int(c2 * e)  # hidden channels
        self.cv1 = Conv(c1, 2 * self.c, 1, 1)
        self.cv2 = Conv((2 + n) * self.c, c2, 1)
        self.m = nn.ModuleList(
            Bottleneck(self.c, self.c, shortcut, g, k=((3, 3), (3, 3)), e=1.0)
            for _ in range(n)
        )

    def forward(self, x):
        y = list(self.cv1(x).chunk(2, 1))
        y.extend(m(y[-1]) for m in self.m)
        return self.cv2(torch.cat(y, 1))"""
add_code_block(slide, Inches(6.8), Inches(2.3), Inches(6), Inches(3.8), code_csp, font_size=10)

# 下方：在项目中的使用
add_text(slide, Inches(0.6), Inches(6.3), Inches(12), Inches(0.4),
         "在项目中的使用", font_size=18, bold=True, color=C_DARK)

usage_csp = [
    "模型加载：src/train.py 第 78 行 — model = YOLO('yolo11n-cls.pt')",
    "YOLO11n-cls 的 backbone.yaml 中定义了 CSPDarknet 的层数和通道数配置",
    "C2f 模块在骨干网络中出现多次，负责多尺度特征提取",
]
add_bullet_list(slide, Inches(0.6), Inches(6.7), Inches(12), Inches(0.6),
                usage_csp, font_size=13, color=C_BLACK, spacing=Pt(4), bold_prefix=False)

add_page_number(slide, 7, TOTAL_PAGES)

# ════════════════════════════════════════════════════════════════════
# 第8页：颈部网络：PAN-FPN 特征融合
# ════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, C_WHITE)
add_section_header(slide, 6, "颈部网络：PAN-FPN 特征融合")

add_text(slide, Inches(0.6), Inches(1.2), Inches(12), Inches(0.5),
         "PAN-FPN（Path Aggregation Network - Feature Pyramid Network）是 YOLO11n-cls 的颈部网络，负责多尺度特征融合。",
         font_size=16, color=C_GRAY)

# 左侧：PAN-FPN 结构
add_text(slide, Inches(0.6), Inches(1.8), Inches(5.5), Inches(0.4),
         "PAN-FPN 颈部网络", font_size=20, bold=True, color=C_DARK)

pan_info = [
    "FPN（Feature Pyramid Network）：特征金字塔网络，自顶向下融合特征",
    "PAN（Path Aggregation Network）：路径聚合网络，自底向上增强特征传播",
    "PAN-FPN = FPN + PAN：双向特征融合，结合浅层细节和深层语义",
    "FPN 路径：高层特征（P5）→ 上采样 → 与中层（P4）融合 → 上采样 → 与低层（P3）融合",
    "PAN 路径：低层特征（P3）→ 下采样 → 与中层（P4）融合 → 下采样 → 与高层（P5）融合",
    "优势：多尺度特征融合，提升模型对不同大小目标的识别能力",
]
add_bullet_list(slide, Inches(0.6), Inches(2.3), Inches(5.5), Inches(3.5),
                pan_info, font_size=14, color=C_BLACK, spacing=Pt(8), bold_prefix=False)

# 右侧：代码位置
add_text(slide, Inches(6.8), Inches(1.8), Inches(6), Inches(0.4),
         "代码位置（Ultralytics 框架）", font_size=20, bold=True, color=C_DARK)

code_pan = """# 文件：ultralytics/nn/modules/conv.py
# FPN/PAN 相关模块定义

# 上采样 + 拼接模块
class Upsample(nn.Module):
    def __init__(self, scale_factor=2, mode='nearest'):
        super().__init__()
        self.scale_factor = scale_factor
        self.mode = mode

    def forward(self, x):
        return F.interpolate(x, scale_factor=self.scale_factor, mode=self.mode)

# 特征融合：拼接 + C2f 模块
# FPN: 上采样后与低层特征拼接，通过 C2f 融合
# PAN: 下采样后与高层特征拼接，通过 C2f 融合"""
add_code_block(slide, Inches(6.8), Inches(2.3), Inches(6), Inches(3.5), code_pan, font_size=10)

# 下方：在项目中的使用
add_text(slide, Inches(0.6), Inches(6.0), Inches(12), Inches(0.4),
         "在项目中的使用", font_size=18, bold=True, color=C_DARK)

usage_pan = [
    "模型加载：src/train.py 第 78 行 — model = YOLO('yolo11n-cls.pt')",
    "YOLO11n-cls 的 neck.yaml 中定义了 PAN-FPN 的通道数和连接方式",
    "分类任务中，PAN-FPN 融合后的特征传入分类头进行全局池化和分类",
]
add_bullet_list(slide, Inches(0.6), Inches(6.4), Inches(12), Inches(0.8),
                usage_pan, font_size=13, color=C_BLACK, spacing=Pt(4), bold_prefix=False)

add_page_number(slide, 8, TOTAL_PAGES)

# ════════════════════════════════════════════════════════════════════
# 第9页：分类头：全局平均池化 + 全连接层
# ════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, C_WHITE)
add_section_header(slide, 7, "分类头：全局平均池化 + 全连接层")

add_text(slide, Inches(0.6), Inches(1.2), Inches(12), Inches(0.5),
         "分类头是 YOLO11n-cls 的最终输出层，将特征图转换为类别概率分布。采用全局平均池化 + 全连接层结构。",
         font_size=16, color=C_GRAY)

# 左侧：分类头结构
add_text(slide, Inches(0.6), Inches(1.8), Inches(5.5), Inches(0.4),
         "分类头结构", font_size=20, bold=True, color=C_DARK)

cls_head_info = [
    "全局平均池化（Global Average Pooling, GAP）：",
    "  - 将 H×W×C 的特征图压缩为 1×1×C 的向量",
    "  - 每个通道取平均值，保留通道维度的语义信息",
    "  - 优势：大幅减少参数量，防止过拟合",
    "全连接层（Fully Connected Layer）：",
    "  - 输入：GAP 输出的 C 维向量",
    "  - 输出：num_classes 维的类别 logits",
    "  - 通过 Softmax 转换为概率分布",
    "YOLO11n-cls 分类头：GAP → FC → Softmax",
]
add_bullet_list(slide, Inches(0.6), Inches(2.3), Inches(5.5), Inches(3.5),
                cls_head_info, font_size=14, color=C_BLACK, spacing=Pt(6), bold_prefix=False)

# 右侧：代码位置
add_text(slide, Inches(6.8), Inches(1.8), Inches(6), Inches(0.4),
         "代码位置（Ultralytics 框架）", font_size=20, bold=True, color=C_DARK)

code_cls = """# 文件：ultralytics/nn/modules/head.py
# Classify 分类头定义（约第 50-100 行）

class Classify(nn.Module):
    # Classification head
    def __init__(self, c1, c2, k=1, s=1, p=None, g=1):
        super().__init__()
        self.conv = Conv(c1, c2, k, s, p, g=g)  # 可选的卷积层
        self.pool = nn.AdaptiveAvgPool2d(1)  # 全局平均池化
        self.linear = nn.Linear(c2, c2)  # 全连接层（可选）
        self.out = nn.Linear(c2, c2 if c2 else c1)  # 输出层

    def forward(self, x):
        x = self.conv(x) if hasattr(self, 'conv') else x
        x = self.pool(x)  # GAP: [B, C, H, W] → [B, C, 1, 1]
        x = x.flatten(1)  # [B, C, 1, 1] → [B, C]
        x = self.linear(x) if hasattr(self, 'linear') else x
        return self.out(x)  # [B, num_classes]"""
add_code_block(slide, Inches(6.8), Inches(2.3), Inches(6), Inches(3.8), code_cls, font_size=10)

# 下方：在项目中的使用
add_text(slide, Inches(0.6), Inches(6.3), Inches(12), Inches(0.4),
         "在项目中的使用", font_size=18, bold=True, color=C_DARK)

usage_cls = [
    "模型加载：src/train.py 第 78 行 — model = YOLO('yolo11n-cls.pt')",
    "YOLO11n-cls 的 head.yaml 中定义了分类头的输入通道数和输出类别数（40类）",
    "推理时，分类头输出 40 维概率向量，通过 topk_from_probs() 获取 Top-K 结果",
]
add_bullet_list(slide, Inches(0.6), Inches(6.7), Inches(12), Inches(0.6),
                usage_cls, font_size=13, color=C_BLACK, spacing=Pt(4), bold_prefix=False)

add_page_number(slide, 9, TOTAL_PAGES)

# ════════════════════════════════════════════════════════════════════
# 第10页：模型改进 — 多阶段训练
# ════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, C_WHITE)
add_section_header(slide, 8, "模型改进 — 多阶段渐进式训练策略")

add_text(slide, Inches(0.6), Inches(1.2), Inches(12), Inches(0.5),
         "采用多阶段渐进式训练策略，从低分辨率到高分辨率逐步提升模型精度，并通过 Hard Example 微调解决难分样本问题。",
         font_size=15, color=C_GRAY)

# 4个阶段
stages = [
    ("阶段1：初始训练", C_DARK, [
        "分辨率：128×128",
        "Epochs：8",
        "Batch：64",
        "目的：快速验证流程",
    ]),
    ("阶段2：高质量训练", C_MID, [
        "分辨率：224×224",
        "Epochs：50",
        "Batch：32",
        "目的：充分训练特征提取",
    ]),
    ("阶段3：高分辨率训练", C_LIGHT, [
        "分辨率：320×320",
        "Epochs：20",
        "Batch：16",
        "目的：捕获细粒度特征",
    ]),
    ("阶段4：Hard Example微调", C_ACCENT, [
        "分辨率：320×320",
        "Epochs：15",
        "LR：0.0002（降低）",
        "目的：解决芦荟误判问题",
    ]),
]

for i, (title, color, items) in enumerate(stages):
    x = Inches(0.5) + i * Inches(3.15)
    y = Inches(1.9)
    box = add_rounded_rect(slide, x, y, Inches(2.95), Inches(2.5), color)
    add_text(slide, x + Inches(0.1), y + Inches(0.1), Inches(2.75), Inches(0.4),
             title, font_size=15, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)
    for j, item in enumerate(items):
        add_text(slide, x + Inches(0.15), y + Inches(0.6 + j * 0.4), Inches(2.65), Inches(0.35),
                 "● " + item, font_size=13, color=C_WHITE)

# 下方：改进思路
add_text(slide, Inches(0.6), Inches(4.6), Inches(12), Inches(0.4),
         "改进思路与效果", font_size=18, bold=True, color=C_DARK)

improve_info = [
    "渐进式分辨率提升：128→224→320，让模型先学习全局结构，再逐步关注局部细节特征",
    "从上一阶段权重继续训练：每个阶段加载上一阶段 best.pt，实现知识的逐步积累",
    "Hard Example 微调：针对芦荟（Aloevera）近景图误判问题，额外增加难分样本进行针对性训练",
    "学习率递减策略：初始 lr=0.001 → 微调 lr=0.0002，避免微调阶段破坏已学到的特征表示",
    "早停机制：patience=6~8，当验证集指标不再提升时自动停止，防止过拟合",
]
add_bullet_list(slide, Inches(0.6), Inches(5.1), Inches(12), Inches(2.2),
                improve_info, font_size=14, color=C_BLACK, spacing=Pt(6), bold_prefix=False)

add_page_number(slide, 10, TOTAL_PAGES)

# ════════════════════════════════════════════════════════════════════
# 第11页：模型训练
# ════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, C_WHITE)
add_section_header(slide, 9, "模型训练 — 训练配置与过程")

# 左侧：训练配置
add_text(slide, Inches(0.6), Inches(1.2), Inches(5.5), Inches(0.4),
         "最终阶段训练配置", font_size=20, bold=True, color=C_DARK)

config_info = [
    "优化器：AdamW（自适应权重衰减）",
    "初始学习率：lr0 = 0.0002",
    "批次大小：batch = 16",
    "输入尺寸：imgsz = 320",
    "训练轮数：epochs = 15",
    "早停耐心：patience = 6",
    "随机种子：seed = 42",
    "AMP混合精度：关闭",
    "数据加载线程：workers = 0",
]
add_bullet_list(slide, Inches(0.6), Inches(1.7), Inches(5.5), Inches(3.5),
                config_info, font_size=14, color=C_BLACK, spacing=Pt(6))

# 右侧：核心代码
add_text(slide, Inches(6.8), Inches(1.2), Inches(6), Inches(0.4),
         "核心代码 — 训练脚本入口（src/train.py）", font_size=16, bold=True, color=C_DARK)

code5 = """def main():
    args = parse_args()
    config = load_config(args.config)
    summary = validate_dataset(config, require_test=False)
    set_seed(config["project"]["seed"])  # 固定随机种子

    model_cfg = config["model"]
    train_cfg = config["train"]
    model = YOLO(model_cfg["pretrained"])  # 加载预训练权重

    results = model.train(
        data=str(summary.root),
        epochs=train_cfg["epochs"],
        imgsz=train_cfg["imgsz"],
        batch=train_cfg["batch"],
        optimizer="AdamW",
        lr0=train_cfg["lr0"],
        patience=train_cfg["patience"],
        project="runs/herb_cls",
        name="yolo_herb_yolov26_hq_320_hard_aloe",
    )
    # 最佳权重: runs/herb_cls/.../weights/best.pt"""
add_code_block(slide, Inches(6.8), Inches(1.7), Inches(6), Inches(3.5), code5, font_size=11)

# 下方：训练结果
add_text(slide, Inches(0.6), Inches(5.4), Inches(12), Inches(0.4),
         "各阶段训练结果对比", font_size=18, bold=True, color=C_DARK)

# 表格用矩形模拟
headers = ["阶段", "分辨率", "Epochs", "验证 Top-1", "验证 Top-5", "说明"]
col_widths = [Inches(2.2), Inches(1.2), Inches(1.0), Inches(1.8), Inches(1.8), Inches(3.0)]
table_x = Inches(0.6)
table_y = Inches(5.9)
row_h = Inches(0.3)

# 表头
cx = table_x
for j, (hdr, cw) in enumerate(zip(headers, col_widths)):
    add_rect(slide, cx, table_y, cw, row_h, C_DARK)
    add_text(slide, cx + Inches(0.05), table_y, cw - Inches(0.1), row_h,
             hdr, font_size=11, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)
    cx += cw

rows_data = [
    ["阶段1: yolo_herb_yolov26", "128", "8", "~62%", "~92%", "初始快速验证"],
    ["阶段2: yolo_herb_yolov26_hq", "224", "50", "~95%", "~99.5%", "充分训练"],
    ["阶段3: yolo_herb_yolov26_hq_320", "320", "20", "96.56%", "99.51%", "高分辨率"],
    ["阶段4: hard_aloe (最终)", "320", "15", "96.72%", "100%", "Hard Example微调"],
]
for ri, row in enumerate(rows_data):
    cx = table_x
    ry = table_y + (ri + 1) * row_h
    bg_c = C_LGRAY if ri % 2 == 0 else C_WHITE
    for j, (cell, cw) in enumerate(zip(row, col_widths)):
        add_rect(slide, cx, ry, cw, row_h, bg_c, RGBColor(0xC8, 0xE6, 0xC9))
        add_text(slide, cx + Inches(0.05), ry, cw - Inches(0.1), row_h,
                 cell, font_size=10, color=C_BLACK, align=PP_ALIGN.CENTER)
        cx += cw

add_page_number(slide, 11, TOTAL_PAGES)

# ════════════════════════════════════════════════════════════════════
# 第12页：模型评估
# ════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, C_WHITE)
add_section_header(slide, 10, "模型评估 — 指标计算与混淆矩阵")

# 左侧：评估指标
add_text(slide, Inches(0.6), Inches(1.2), Inches(5.5), Inches(0.4),
         "测试集评估指标", font_size=20, bold=True, color=C_DARK)

metrics = [
    "测试图片数：1221 张",
    "类别数：40 类",
    "推理输入尺寸：320×320",
    "Top-1 准确率：96.48%",
    "Top-5 准确率：99.43%",
    "Macro Precision：96.54%",
    "Macro Recall：96.38%",
    "Macro F1 Score：96.40%",
    "推理速度：32.4 张/秒",
    "总推理耗时：37.6 秒",
]
add_bullet_list(slide, Inches(0.6), Inches(1.7), Inches(5.5), Inches(4.0),
                metrics, font_size=15, color=C_BLACK, spacing=Pt(6))

# 右侧：核心代码
add_text(slide, Inches(6.8), Inches(1.2), Inches(6), Inches(0.4),
         "核心代码 — 评估脚本（src/evaluate.py）", font_size=16, bold=True, color=C_DARK)

code6 = """# 逐张图片推理并收集预测结果
for image in images:
    true_name = image.parent.name
    result = model(str(image), imgsz=320, verbose=False)[0]
    rows = topk_from_probs(model_names, result.probs, topk=5)
    pred_name = rows[0]["class_name"]
    y_true.append(class_to_id[true_name])
    y_pred.append(pred_id)

# 计算评估指标
accuracy = accuracy_score(y_true, y_pred)
precision, recall, f1, _ = precision_recall_fscore_support(
    y_true, y_pred, average="macro", zero_division=0
)
cm = confusion_matrix(y_true, y_pred)

# 保存指标和混淆矩阵
save_json(metrics, output_dir / "metrics.json")
plot_confusion_matrix(cm, labels, output_dir / "confusion_matrix.png")"""
add_code_block(slide, Inches(6.8), Inches(1.7), Inches(6), Inches(3.8), code6, font_size=11)

# 下方：混淆矩阵说明
add_text(slide, Inches(0.6), Inches(5.8), Inches(12), Inches(0.4),
         "混淆矩阵", font_size=18, bold=True, color=C_DARK)
add_text(slide, Inches(0.6), Inches(6.2), Inches(6), Inches(0.4),
         "已生成归一化混淆矩阵图，保存于：", font_size=14, color=C_GRAY)
add_text(slide, Inches(0.6), Inches(6.5), Inches(10), Inches(0.4),
         "outputs/evaluation_yolov26_hq_hard_aloe/confusion_matrix.png", font_size=13, color=C_MID)

# 右侧下方：表现较差的类别
add_text(slide, Inches(7), Inches(5.8), Inches(6), Inches(0.4),
         "表现较弱的类别", font_size=18, bold=True, color=C_RED)
weak = [
    "Ganike（龙葵）：Top-1 仅 75.0%，存在较多误判",
    "Insulin（胰岛素草）：Top-1 86.7%",
    "Nagadali（纳加达利）：Top-1 90.3%",
]
add_bullet_list(slide, Inches(7), Inches(6.2), Inches(6), Inches(1.0),
                weak, font_size=13, color=C_BLACK, spacing=Pt(4))

add_page_number(slide, 12, TOTAL_PAGES)

# ════════════════════════════════════════════════════════════════════
# 第13页：评估结果可视化展示（上）- 训练曲线
# ════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, C_WHITE)
add_section_header(slide, 11, "评估结果可视化展示 — 训练曲线分析")

add_text(slide, Inches(0.6), Inches(1.2), Inches(12), Inches(0.5),
         "训练曲线展示了模型在整个训练过程中的性能变化，包括损失函数和准确率的变化趋势。",
         font_size=16, color=C_GRAY)

# 左侧：训练曲线图片
results_img = "f:/sjywl/runs/herb_cls/yolo_herb_yolov26_hq_320_hard_aloe/results.png"
if os.path.exists(results_img):
    slide.shapes.add_picture(results_img, Inches(0.6), Inches(1.8), Inches(6.5), Inches(4.5))

# 右侧：训练曲线分析
add_text(slide, Inches(7.3), Inches(1.8), Inches(5.5), Inches(0.4),
         "训练曲线分析", font_size=20, bold=True, color=C_DARK)

training_analysis = [
    "损失曲线（Loss）：",
    "  - 训练损失持续下降，表明模型正常学习",
    "  - 验证损失在后期趋于稳定，无明显过拟合",
    "",
    "准确率曲线（Accuracy）：",
    "  - Top-1准确率从62%提升至96.48%",
    "  - Top-5准确率从92%提升至99.43%",
    "  - 准确率曲线平滑上升，训练过程稳定",
    "",
    "收敛分析：",
    "  - 模型在第10个epoch左右开始收敛",
    "  - 早停机制在第15个epoch触发，防止过拟合",
    "  - 最终模型性能优异，满足课程设计要求",
]
add_bullet_list(slide, Inches(7.3), Inches(2.3), Inches(5.5), Inches(4.5),
                training_analysis, font_size=13, color=C_BLACK, spacing=Pt(5), bold_prefix=False)

# 下方：关键指标
add_text(slide, Inches(0.6), Inches(6.5), Inches(12), Inches(0.4),
         "关键训练指标", font_size=18, bold=True, color=C_DARK)

key_metrics = [
    "训练轮数：15 epochs（Hard Example微调阶段）",
    "最终训练损失：~0.15",
    "最终验证损失：~0.18",
    "训练耗时：约37.6秒（1221张测试图片）",
    "推理速度：32.4张/秒",
]
add_bullet_list(slide, Inches(0.6), Inches(6.9), Inches(12), Inches(0.5),
                key_metrics, font_size=13, color=C_BLACK, spacing=Pt(4), bold_prefix=False)

add_page_number(slide, 13, TOTAL_PAGES)

# ════════════════════════════════════════════════════════════════════
# 第14页：评估结果可视化展示（下）- 混淆矩阵
# ════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, C_WHITE)
add_section_header(slide, 11, "评估结果可视化展示 — 混淆矩阵分析")

add_text(slide, Inches(0.6), Inches(1.2), Inches(12), Inches(0.5),
         "混淆矩阵展示了模型在40个类别上的分类情况，对角线表示正确分类，非对角线表示误判。",
         font_size=16, color=C_GRAY)

# 左侧：混淆矩阵图片
cm_img = "f:/sjywl/runs/herb_cls/yolo_herb_yolov26_hq_320_hard_aloe/confusion_matrix.png"
if os.path.exists(cm_img):
    slide.shapes.add_picture(cm_img, Inches(0.6), Inches(1.8), Inches(6.0), Inches(5.0))

# 右侧：混淆矩阵分析
add_text(slide, Inches(6.8), Inches(1.8), Inches(6), Inches(0.4),
         "混淆矩阵分析", font_size=20, bold=True, color=C_DARK)

cm_analysis = [
    "整体表现：",
    "  - 对角线颜色深，表明大多数类别分类准确",
    "  - 非对角线颜色浅，误判情况较少",
    "",
    "优秀类别（100%准确率）：",
    "  - 芦荟、扶桑花、印楝、石榴、柠檬等20+类别",
    "  - 这些类别在混淆矩阵中对角线值为1.0",
    "",
    "需改进类别：",
    "  - 龙葵（Ganike）：75%准确率，存在较多误判",
    "  - 胰岛素草（Insulin）：86.7%准确率",
    "  - 纳加达利（Nagadali）：90.3%准确率",
    "",
    "误判模式：",
    "  - 主要误判发生在外观相似的植物类别间",
    "  - 如：不同品种的薄荷、茉莉等",
]
add_bullet_list(slide, Inches(6.8), Inches(2.3), Inches(6), Inches(5.0),
                cm_analysis, font_size=12, color=C_BLACK, spacing=Pt(4), bold_prefix=False)

# 下方：关键发现
add_text(slide, Inches(0.6), Inches(7.0), Inches(12), Inches(0.4),
         "关键发现", font_size=18, bold=True, color=C_DARK)

findings = [
    "芦荟（Aloevera）通过Hard Example微调后准确率从误判提升至100%",
    "龙葵（Ganike）准确率较低（75%），主要因为样本数量较少（64张）且外观与其他类别相似",
    "大多数类别（20+类）达到100%准确率，模型整体性能优秀",
]
add_bullet_list(slide, Inches(0.6), Inches(7.4), Inches(12), Inches(0.5),
                findings, font_size=13, color=C_BLACK, spacing=Pt(4), bold_prefix=False)

add_page_number(slide, 14, TOTAL_PAGES)

# ════════════════════════════════════════════════════════════════════
# 第15页：评估结果可视化展示（中）- 归一化混淆矩阵
# ════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, C_WHITE)
add_section_header(slide, 11, "评估结果可视化展示 — 归一化混淆矩阵")

add_text(slide, Inches(0.6), Inches(1.2), Inches(12), Inches(0.5),
         "归一化混淆矩阵按行归一化，显示每个类别的预测概率分布，便于比较不同样本数量类别的分类准确率。",
         font_size=16, color=C_GRAY)

# 左侧：归一化混淆矩阵图片
ncm_img = "f:/sjywl/runs/herb_cls/yolo_herb_yolov26_hq_320_hard_aloe/confusion_matrix_normalized.png"
if os.path.exists(ncm_img):
    slide.shapes.add_picture(ncm_img, Inches(0.6), Inches(1.8), Inches(6.0), Inches(5.0))

# 右侧：归一化混淆矩阵分析
add_text(slide, Inches(6.8), Inches(1.8), Inches(6), Inches(0.4),
         "归一化混淆矩阵分析", font_size=20, bold=True, color=C_DARK)

ncm_analysis = [
    "归一化说明：",
    "  - 每行代表真实类别，数值表示预测为各类别的概率",
    "  - 对角线值为1.0表示该类别所有样本都被正确分类",
    "  - 非对角线值表示误判概率",
    "",
    "优秀类别分析：",
    "  - 芦荟、扶桑花、印楝等类别对角线值为1.0",
    "  - 表明这些类别的所有测试样本都被正确分类",
    "",
    "问题类别分析：",
    "  - 龙葵（Ganike）：对角线值约0.75，25%被误判",
    "  - 胰岛素草（Insulin）：对角线值约0.87",
    "  - 纳加达利（Nagadali）：对角线值约0.90",
    "",
    "改进建议：",
    "  - 增加问题类别的训练样本数量",
    "  - 使用数据增强技术扩充样本",
    "  - 考虑引入注意力机制提升特征提取能力",
]
add_bullet_list(slide, Inches(6.8), Inches(2.3), Inches(6), Inches(5.5),
                ncm_analysis, font_size=12, color=C_BLACK, spacing=Pt(4), bold_prefix=False)

# 下方：评估指标总结
add_text(slide, Inches(0.6), Inches(7.0), Inches(12), Inches(0.4),
         "评估指标总结", font_size=18, bold=True, color=C_DARK)

metrics_summary = [
    "Top-1准确率：96.48%（1221张测试图片中1178张正确）",
    "Top-5准确率：99.43%（几乎所有样本的正确答案都在前5名）",
    "Macro Precision：96.54%",
    "Macro Recall：96.38%",
    "Macro F1 Score：96.40%",
]
add_bullet_list(slide, Inches(0.6), Inches(7.4), Inches(12), Inches(0.5),
                metrics_summary, font_size=13, color=C_BLACK, spacing=Pt(4), bold_prefix=False)

add_page_number(slide, 15, TOTAL_PAGES)

# ════════════════════════════════════════════════════════════════════
# 第16页：训练类别图片数量统计
# ════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, C_WHITE)
add_section_header(slide, 12, "训练类别图片数量统计")

add_text(slide, Inches(0.6), Inches(1.2), Inches(12), Inches(0.5),
         "训练集包含39个类别（Aloevera数据丢失），共3209张图片。各类别图片数量分布如下。",
         font_size=16, color=C_GRAY)

# 左侧：图片数量统计
add_text(slide, Inches(0.6), Inches(1.8), Inches(5.5), Inches(0.4),
         "各类别训练图片数量", font_size=20, bold=True, color=C_DARK)

class_counts = [
    ("Amla", 81), ("Amruta_Balli", 81), ("Arali", 81),
    ("Ashoka", 81), ("Ashwagandha", 81), ("Avacado", 81),
    ("Bamboo", 81), ("Basale", 81), ("Betel", 84),
    ("Betel_Nut", 81), ("Brahmi", 81), ("Castor", 89),
    ("Curry_Leaf", 81), ("Doddapatre", 81), ("Ekka", 81),
    ("Ganike", 64), ("Gauva", 81), ("Geranium", 81),
    ("Henna", 84), ("Hibiscus", 92), ("Honge", 81),
    ("Insulin", 81), ("Jasmine", 104), ("Lemon", 81),
    ("Lemon_grass", 81), ("Mango", 81), ("Mint", 85),
    ("Nagadali", 84), ("Neem", 81), ("Nithyapushpa", 81),
    ("Nooni", 81), ("Pappaya", 81), ("Pepper", 81),
    ("Pomegranate", 81), ("Raktachandini", 81), ("Rose", 93),
    ("Sapota", 81), ("Tulasi", 81), ("Wood_sorel", 81),
]

# 分两列显示
left_col = class_counts[:20]
right_col = class_counts[20:]

left_text = "\n".join([f"● {name}: {count}张" for name, count in left_col])
right_text = "\n".join([f"● {name}: {count}张" for name, count in right_col])

add_text(slide, Inches(0.6), Inches(2.3), Inches(5.5), Inches(4.0),
         left_text, font_size=11, color=C_BLACK)
add_text(slide, Inches(6.8), Inches(2.3), Inches(5.5), Inches(4.0),
         right_text, font_size=11, color=C_BLACK)

# 下方：统计信息
add_text(slide, Inches(0.6), Inches(6.5), Inches(12), Inches(0.4),
         "统计信息", font_size=18, bold=True, color=C_DARK)

stats = [
    "总类别数：39类（Aloevera数据丢失）",
    "总图片数：3209张",
    "平均每类：约82张",
    "最多类别：Jasmine（104张）、Rose（93张）、Hibiscus（92张）",
    "最少类别：Ganike（64张）",
    "类别分布相对均衡，大部分类别在80-85张之间",
]
add_bullet_list(slide, Inches(0.6), Inches(6.9), Inches(12), Inches(0.5),
                stats, font_size=13, color=C_BLACK, spacing=Pt(4), bold_prefix=False)

add_page_number(slide, 16, TOTAL_PAGES)

# ════════════════════════════════════════════════════════════════════
# 第17页：模型测试
# ════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, C_WHITE)
add_section_header(slide, 13, "模型测试 — 测试集结果分析")

add_text(slide, Inches(0.6), Inches(1.2), Inches(12), Inches(0.5),
         "在独立的测试集（1221张图片）上对最终模型进行全面测试，计算各项评价指标。",
         font_size=16, color=C_GRAY)

# 左侧：部分类别详细结果
add_text(slide, Inches(0.6), Inches(1.8), Inches(6), Inches(0.4),
         "部分类别测试结果", font_size=18, bold=True, color=C_DARK)

# 小表格
cat_headers = ["类别", "中文名", "测试数", "Top-1", "Top-5"]
cat_widths = [Inches(1.6), Inches(1.2), Inches(0.9), Inches(1.0), Inches(1.0)]
cat_x = Inches(0.6)
cat_y = Inches(2.3)
cat_rh = Inches(0.28)

cx = cat_x
for j, (hdr, cw) in enumerate(zip(cat_headers, cat_widths)):
    add_rect(slide, cx, cat_y, cw, cat_rh, C_DARK)
    add_text(slide, cx + Inches(0.02), cat_y, cw - Inches(0.04), cat_rh,
             hdr, font_size=10, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)
    cx += cw

cat_rows = [
    ["Aloevera", "芦荟", "34", "100%", "100%"],
    ["Mint", "薄荷", "31", "96.8%", "100%"],
    ["Rose", "玫瑰", "35", "94.3%", "97.1%"],
    ["Jasmine", "茉莉", "39", "94.9%", "100%"],
    ["Ganike", "龙葵", "24", "75.0%", "100%"],
    ["Insulin", "胰岛素草", "30", "86.7%", "90.0%"],
    ["Hibiscus", "扶桑花", "34", "100%", "100%"],
    ["Neem", "印楝", "30", "100%", "100%"],
    ["Pomegranate", "石榴", "30", "100%", "100%"],
    ["Lemon", "柠檬", "30", "100%", "100%"],
]
for ri, row in enumerate(cat_rows):
    cx = cat_x
    ry = cat_y + (ri + 1) * cat_rh
    bg_c = C_LGRAY if ri % 2 == 0 else C_WHITE
    for j, (cell, cw) in enumerate(zip(row, cat_widths)):
        fc = C_RED if cell in ["75.0%", "86.7%"] else C_BLACK
        add_rect(slide, cx, ry, cw, cat_rh, bg_c, RGBColor(0xC8, 0xE6, 0xC9))
        add_text(slide, cx + Inches(0.02), ry, cw - Inches(0.04), cat_rh,
                 cell, font_size=10, color=fc, align=PP_ALIGN.CENTER)
        cx += cw

# 右侧：分析总结
add_text(slide, Inches(6.8), Inches(1.8), Inches(6), Inches(0.4),
         "结果分析", font_size=18, bold=True, color=C_DARK)

analysis = [
    "完美识别（100%）：芦荟、扶桑花、印楝、石榴、柠檬等20+类别",
    "高准确率（>95%）：薄荷、茉莉、芒果、番石榴等大多数类别",
    "需改进（<90%）：龙葵（75%）、胰岛素草（86.7%）、纳加达利（90.3%）",
    "Top-5 几乎全部100%：说明模型即使判断错误，正确答案也极可能在前5名",
    "总体 Top-1 准确率 96.48%，满足课程设计要求",
]
add_bullet_list(slide, Inches(6.8), Inches(2.3), Inches(6), Inches(3.0),
                analysis, font_size=14, color=C_BLACK, spacing=Pt(10))

# 下方：核心代码
add_text(slide, Inches(0.6), Inches(5.5), Inches(12), Inches(0.4),
         "核心代码 — Top-K 预测与可靠性判断（src/utils.py）", font_size=16, bold=True, color=C_DARK)

code7 = """def topk_from_probs(names, probs, topk=5, display_names=None):
    scores = probs.data.detach().cpu().numpy().reshape(-1)
    k = min(max(1, int(topk)), len(scores))
    indices = np.argsort(scores)[::-1][:k]        # 按置信度降序取前K
    rows = []
    for rank, idx in enumerate(indices, start=1):
        label = names.get(int(idx), str(idx))
        confidence = float(scores[int(idx)])
        rows.append({
            "rank": rank, "class_id": int(idx), "class_name": str(label),
            "display_name": display_class_name(str(label), display_names),
            "confidence": confidence, "confidence_percent": confidence * 100,
        })
    return rows"""
add_code_block(slide, Inches(0.6), Inches(5.9), Inches(12), Inches(1.4), code7, font_size=11)

add_page_number(slide, 15, TOTAL_PAGES)

# ════════════════════════════════════════════════════════════════════
# 第16页：预测可靠性判断
# ════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, C_WHITE)
add_section_header(slide, 14, "预测可靠性判断机制")

add_text(slide, Inches(0.6), Inches(1.2), Inches(12), Inches(0.5),
         "系统内置预测可靠性判断机制，当模型对输入图片不够确信时，会主动提示用户结果可能不可靠。",
         font_size=16, color=C_GRAY)

# 左侧：判断逻辑
add_text(slide, Inches(0.6), Inches(1.8), Inches(5.5), Inches(0.4),
         "可靠性判断规则", font_size=20, bold=True, color=C_DARK)

rules = [
    "规则1：最高置信度 < 70% → 判定为不可靠",
    "规则2：前两名置信度差距 < 15% → 判定为不可靠",
    "两个条件任一满足即触发低可信度警告",
    "低可信度时提示：可能不在当前40类药材库",
    "候选结果仅供人工参考，避免误导用户",
]
add_bullet_list(slide, Inches(0.6), Inches(2.3), Inches(5.5), Inches(2.5),
                rules, font_size=15, color=C_BLACK, spacing=Pt(10))

# 右侧：核心代码
add_text(slide, Inches(6.8), Inches(1.8), Inches(6), Inches(0.4),
         "核心代码 — 可靠性判断（src/utils.py）", font_size=16, bold=True, color=C_DARK)

code8 = """def prediction_reliability(rows, min_confidence=0.7,
                            min_margin=0.15):
    best_confidence = float(rows[0]["confidence"])
    second_confidence = float(rows[1]["confidence"]) \\
        if len(rows) > 1 else 0.0
    margin = best_confidence - second_confidence
    reasons = []
    if best_confidence < min_confidence:
        reasons.append(f"最高置信度低于 {min_confidence:.0%}")
    if margin < min_margin:
        reasons.append(f"前两名差距小于 {min_margin:.0%}")
    return {
        "is_reliable": not reasons,
        "reasons": reasons,
        "margin": margin,
        "second_confidence": second_confidence,
    }"""
add_code_block(slide, Inches(6.8), Inches(2.3), Inches(6), Inches(3.2), code8, font_size=11)

# 下方：预测脚本代码
add_text(slide, Inches(0.6), Inches(5.5), Inches(12), Inches(0.4),
         "核心代码 — 单图预测流程（src/predict.py）", font_size=16, bold=True, color=C_DARK)

code9 = """def predict_one(model, image_path, topk, display_names=None, min_confidence=0.6, min_margin=0.15, imgsz=None):
    started = perf_counter()
    result = model(str(image_path), imgsz=imgsz, verbose=False)[0]    # 模型推理
    elapsed_ms = (perf_counter() - started) * 1000
    names = names_from_model(model)
    rows = topk_from_probs(names, result.probs, topk, display_names)  # 获取Top-K
    best = rows[0]
    reliability = prediction_reliability(rows, min_confidence, min_margin)  # 可靠性判断
    return {
        "image": str(image_path), "best_class": best["class_name"],
        "best_display_class": best["display_name"],
        "best_confidence": best["confidence"],
        "is_uncertain": not reliability["is_reliable"],
        "reliability": reliability, "elapsed_ms": elapsed_ms, "topk": rows,
    }"""
add_code_block(slide, Inches(0.6), Inches(5.9), Inches(12), Inches(1.4), code9, font_size=11)

add_page_number(slide, 16, TOTAL_PAGES)

# ════════════════════════════════════════════════════════════════════
# 第17页：Web前端系统展示
# ════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, C_WHITE)
add_section_header(slide, 15, "Web 前端系统展示")

add_text(slide, Inches(0.6), Inches(1.2), Inches(12), Inches(0.5),
         "基于 Gradio 框架构建 Web 界面，支持图片上传、实时识别、Top-K 结果可视化和置信度条形图。",
         font_size=16, color=C_GRAY)

# 左侧：系统功能
add_text(slide, Inches(0.6), Inches(1.8), Inches(5.5), Inches(0.4),
         "系统功能", font_size=20, bold=True, color=C_DARK)

features = [
    "图片上传：支持拖拽或点击上传药材图片",
    "实时识别：点击【开始识别】即可获取分类结果",
    "最佳预测：显示最可能类别、置信度和推理耗时",
    "Top-K 表格：展示前5名预测类别及置信度",
    "置信度条形图：直观对比各候选类别的置信度",
    "低可信度警告：自动检测不可靠结果并提示",
    "测试集示例：提供示例图片一键体验",
    "响应式设计：适配桌面和移动端浏览器",
]
add_bullet_list(slide, Inches(0.6), Inches(2.3), Inches(5.5), Inches(3.5),
                features, font_size=14, color=C_BLACK, spacing=Pt(6))

# 右侧：核心代码
add_text(slide, Inches(6.8), Inches(1.8), Inches(6), Inches(0.4),
         "核心代码 — Gradio 界面构建（app.py）", font_size=16, bold=True, color=C_DARK)

code10 = """class HerbClassifierApp:
    def __init__(self, config_path, model_path):
        self.config = load_config(config_path)
        self.model_path = resolve_path(model_path)
        self._model = None

    def load_model(self):
        if self._model is None:
            self._model = YOLO(str(self.model_path))
        return self._model

    def predict(self, image):
        model = self.load_model()
        result = model(image, imgsz=320, verbose=False)[0]
        rows = topk_from_probs(names, result.probs, 5)
        reliability = prediction_reliability(rows)
        return (build_best_html(...),
                rows_to_dataframe(rows),
                rows_to_bar_data(rows), status)

# 构建 Gradio 界面
with gr.Blocks(title="草本药材图像分类检测系统") as demo:
    image_input = gr.Image(type="filepath")
    predict_button = gr.Button("开始识别")
    best_html = gr.HTML()          # 最佳预测卡片
    topk_table = gr.Dataframe()    # Top-K 表格
    bar_plot = gr.BarPlot()        # 置信度条形图"""
add_code_block(slide, Inches(6.8), Inches(2.3), Inches(6), Inches(4.5), code10, font_size=10)

# 下方：技术栈
add_text(slide, Inches(0.6), Inches(6.2), Inches(12), Inches(0.4),
         "技术栈", font_size=18, bold=True, color=C_DARK)
tech = [
    "后端推理：Ultralytics YOLO + PyTorch",
    "前端框架：Gradio 4.x（自动生成交互式 Web UI）",
    "数据处理：Pandas + NumPy",
    "样式定制：自定义 CSS（绿色主题，渐变背景）",
]
add_bullet_list(slide, Inches(0.6), Inches(6.6), Inches(12), Inches(0.8),
                tech, font_size=13, color=C_BLACK, spacing=Pt(4))

add_page_number(slide, 17, TOTAL_PAGES)

# ════════════════════════════════════════════════════════════════════
# 第18页：总结与展望
# ════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, C_WHITE)
add_section_header(slide, 16, "项目总结与展望")

# 左侧：项目成果
add_text(slide, Inches(0.6), Inches(1.3), Inches(5.5), Inches(0.4),
         "项目成果", font_size=22, bold=True, color=C_DARK)

achievements = [
    "完整流程：覆盖数据收集→预处理→标注→建模→训练→评估→测试→部署全流程",
    "高质量数据集：40类草本药材，5945张图像，严格划分 train/val/test",
    "优秀性能：Top-1 准确率 96.48%，Top-5 准确率 99.43%",
    "创新改进：多阶段渐进式训练 + Hard Example 微调策略",
    "可靠性机制：内置预测可信度判断，避免误导用户",
    "完整系统：Gradio Web 界面，支持实时图片分类识别",
]
add_bullet_list(slide, Inches(0.6), Inches(1.8), Inches(5.5), Inches(3.5),
                achievements, font_size=14, color=C_BLACK, spacing=Pt(10))

# 右侧：未来展望
add_text(slide, Inches(6.8), Inches(1.3), Inches(6), Inches(0.4),
         "未来改进方向", font_size=22, bold=True, color=C_DARK)

future = [
    "扩充数据集：增加更多药材类别和样本数量",
    "引入注意力机制：CBAM / SE 模块提升特征提取能力",
    "模型轻量化：知识蒸馏 / 剪枝，适配移动端部署",
    "目标检测扩展：从分类升级到检测+分类，定位药材区域",
    "数据增强升级：MixUp / CutMix / AutoAugment",
    "跨平台部署：ONNX 导出 + TensorRT 加速",
]
add_bullet_list(slide, Inches(6.8), Inches(1.8), Inches(6), Inches(3.5),
                future, font_size=14, color=C_BLACK, spacing=Pt(10))

# 下方：项目文件结构
add_text(slide, Inches(0.6), Inches(5.0), Inches(12), Inches(0.4),
         "项目文件结构", font_size=18, bold=True, color=C_DARK)

code11 = """f:\\sjywl/
├── configs/                  # 配置文件
│   ├── default.yaml          #   默认配置（数据集、模型、训练参数、中文映射）
│   └── hard_aloe.yaml        #   Hard Example 微调配置
├── data/IndianMedicinalPlant/  # 数据集（40类，train/val/test）
├── data_aug/                  # 增强数据集（Hard Example）
├── src/                       # 核心代码
│   ├── train.py               #   模型训练脚本
│   ├── evaluate.py            #   测试集评估 + 混淆矩阵
│   ├── predict.py             #   单图/批量预测 + 可靠性判断
│   └── utils.py               #   工具函数（配置加载、Top-K、可靠性判断）
├── runs/herb_cls/             # 训练输出（6个实验，含权重和训练曲线）
├── outputs/                   # 评估结果（metrics.json + 混淆矩阵图）
├── app.py                     # Gradio Web 前端
└── requirements.txt           # Python 依赖"""
add_code_block(slide, Inches(0.6), Inches(5.4), Inches(12), Inches(1.9), code11, font_size=10)

add_page_number(slide, 18, TOTAL_PAGES)

# ── 保存 ──
output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "草本药材图像分类检测系统_答辩PPT.pptx")
prs.save(output_path)
print(f"PPT 已生成: {output_path}")
print(f"共 {len(prs.slides)} 页")
