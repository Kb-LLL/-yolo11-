# 基于 YOLO 的草本药材图像分类检测系统

本项目是一个基于 YOLO 分类模型的草本药材图像识别系统，使用 `IndianMedicinalPlant` 数据集完成 40 类草本药材分类训练，并提供 Gradio 网页前端用于图片上传、类别预测、Top-K 置信度展示和推理耗时统计。

> 说明：当前数据集没有目标框 bbox 标注，因此本项目实现的是“图像分类识别系统”。项目名称中的“检测”指上传图片后对药材类别进行识别；如需真实目标检测框，需要重新制作 YOLO detection 格式标注数据。

## 项目特点

- 使用 Ultralytics YOLO 分类模型完成 40 类草本药材识别。
- 提供美化版 Gradio 前端，支持上传图片后即时预测。
- 输出最佳预测类别、Top-K 候选类别、置信度条形图和推理耗时。
- 支持命令行单图预测、文件夹批量预测、测试集评估和混淆矩阵生成。
- 增加低可信结果判断：当置信度不足或前两名差距过小时，提示“无法可靠识别”。
- 针对芦荟近景误判样例进行了 hard example 微调，提升演示稳定性。

## 效果指标

最终模型路径：

```text
runs/herb_cls/yolo_herb_yolov26_hq_320_hard_aloe/weights/best.pt
```

在原始测试集 `data/IndianMedicinalPlant/test` 上的评估结果：

| 指标 | 数值 |
| --- | ---: |
| Accuracy | 0.9648 |
| Macro Precision | 0.9654 |
| Macro Recall | 0.9638 |
| Macro F1 | 0.9640 |
| Top-5 Accuracy | 0.9943 |
| Test Images | 1221 |
| Classes | 40 |

专项样例：

| 图片 | 预测结果 |
| --- | --- |
| `data/IndianMedicinalPlant/test/Aloevera/340.jpg` | 芦荟 99.97% |
| 用户上传芦荟近景图 `63.jpg` | 芦荟 99.99% |

评估输出位于：

```text
outputs/evaluation_yolov26_hq_hard_aloe/
  metrics.json
  confusion_matrix.png
```

## 运行界面

启动后浏览器访问：

```text
http://127.0.0.1:7860
```

页面包含：

- 图片上传区
- 最佳预测类别
- Top-K 预测表格
- Top-K 置信度条形图
- 推理耗时
- 数据集类别数、训练集/验证集/测试集数量和模型状态

## 环境要求

推荐环境：

- Windows 10/11
- Python 3.10+
- Conda 环境：`yolov26`
- CUDA GPU 可选，CPU 也可推理但速度较慢

安装依赖：

```powershell
D:\anaconda3\envs\yolov26\python.exe -m pip install -r requirements.txt
```

或：

```powershell
conda activate yolov26
pip install -r requirements.txt
```

## 数据集准备

默认数据集路径：

```text
data/IndianMedicinalPlant
```

目录结构需要保持为分类数据集格式：

```text
data/IndianMedicinalPlant/
  train/
    Aloevera/
    Amla/
    ...
  val/
    Aloevera/
    Amla/
    ...
  test/
    Aloevera/
    Amla/
    ...
```

每个类别对应一个文件夹，文件夹名即模型训练标签。当前项目使用 40 个类别，`train`、`val`、`test` 的类别目录必须保持一致。

## 快速开始

如果已经有训练好的模型权重，直接启动前端：

```powershell
D:\anaconda3\envs\yolov26\python.exe app.py --model runs\herb_cls\yolo_herb_yolov26_hq_320_hard_aloe\weights\best.pt
```

如果不传 `--model`，程序会读取 `configs/default.yaml` 中的默认权重路径：

```powershell
D:\anaconda3\envs\yolov26\python.exe app.py
```

浏览器打开：

```text
http://127.0.0.1:7860
```

## 模型训练

### 1. 第一阶段训练

从旧权重继续训练到 224 分辨率：

```powershell
D:\anaconda3\envs\yolov26\python.exe src\train.py --config configs\default.yaml --epochs 50 --batch 32 --imgsz 224 --model runs\herb_cls\yolo_herb_yolov26\weights\best.pt --name yolo_herb_yolov26_hq --device 0
```

### 2. 第二阶段训练

继续训练到 320 分辨率：

```powershell
D:\anaconda3\envs\yolov26\python.exe src\train.py --config configs\default.yaml --epochs 20 --batch 16 --imgsz 320 --model runs\herb_cls\yolo_herb_yolov26_hq\weights\best.pt --name yolo_herb_yolov26_hq_320 --device 0
```

如果显存不足，可将 `--batch 16` 改为 `--batch 8`。

### 3. Hard Example 微调

针对芦荟近景图误判问题，项目构建了增强数据集：

```text
data_aug/IndianMedicinalPlant_hard
```

该目录是在原始数据集基础上复制得到，并额外加入芦荟近景 hard example 增强样本。原始数据集 `data/IndianMedicinalPlant` 不会被修改。

微调命令：

```powershell
D:\anaconda3\envs\yolov26\python.exe src\train.py --config configs\hard_aloe.yaml --model runs\herb_cls\yolo_herb_yolov26_hq_320\weights\best.pt --epochs 15 --batch 16 --imgsz 320 --lr0 0.0002 --patience 6 --name yolo_herb_yolov26_hq_320_hard_aloe --device 0
```

## 模型评估

在测试集上计算 Accuracy、Precision、Recall、F1、Top-K Accuracy，并保存混淆矩阵：

```powershell
D:\anaconda3\envs\yolov26\python.exe src\evaluate.py --model runs\herb_cls\yolo_herb_yolov26_hq_320_hard_aloe\weights\best.pt --data data\IndianMedicinalPlant --output-dir outputs\evaluation_yolov26_hq_hard_aloe --topk 5
```

输出文件：

```text
outputs/evaluation_yolov26_hq_hard_aloe/metrics.json
outputs/evaluation_yolov26_hq_hard_aloe/confusion_matrix.png
```

`metrics.json` 中包含整体指标和每个类别的 Top-1/Top-5 准确率。

## 命令行预测

单张图片预测：

```powershell
D:\anaconda3\envs\yolov26\python.exe src\predict.py --model runs\herb_cls\yolo_herb_yolov26_hq_320_hard_aloe\weights\best.pt --source data\IndianMedicinalPlant\test\Aloevera\340.jpg --topk 5
```

文件夹批量预测，并保存 CSV：

```powershell
D:\anaconda3\envs\yolov26\python.exe src\predict.py --model runs\herb_cls\yolo_herb_yolov26_hq_320_hard_aloe\weights\best.pt --source data\IndianMedicinalPlant\test --save-csv outputs\predictions.csv
```

## 前端接口验证

验证上传接口是否能返回中文识别结果：

```powershell
D:\anaconda3\envs\yolov26\python.exe -m src.verify_frontend --model runs\herb_cls\yolo_herb_yolov26_hq_320_hard_aloe\weights\best.pt --image data\IndianMedicinalPlant\test\Aloevera\340.jpg
```

成功时会输出：

```text
status=200
contains_chinese_label=True
contains_english_label=False
contains_result=True
```

## 低可信识别策略

配置文件中提供两个阈值：

```yaml
predict:
  min_confidence: 0.70
  min_margin: 0.15
```

判断规则：

- 最高置信度低于 70%，判定为低可信。
- 第一名与第二名置信度差距小于 15 个百分点，判定为低可信。
- 低可信时前端显示“无法可靠识别”，Top-K 候选仅作为人工参考。

该策略用于减少模型对陌生图片、低清晰度图片或非数据集类别图片的过度自信输出。

## 项目结构

```text
.
├── app.py                         # Gradio 网页前端
├── requirements.txt               # Python 依赖
├── README.md                      # 项目说明文档
├── configs/
│   ├── default.yaml               # 默认配置
│   └── hard_aloe.yaml             # 芦荟 hard example 微调配置
├── src/
│   ├── train.py                   # 模型训练
│   ├── evaluate.py                # 测试集评估与混淆矩阵
│   ├── predict.py                 # 单图/批量预测
│   ├── verify_frontend.py         # 前端接口验证
│   ├── simple_web.py              # 无 Gradio 时的备用网页服务
│   └── utils.py                   # 配置、数据集、Top-K 等工具函数
├── data/
│   └── IndianMedicinalPlant/      # 原始数据集
├── data_aug/
│   └── IndianMedicinalPlant_hard/ # hard example 增强数据集
├── runs/                          # 训练输出与模型权重
└── outputs/                       # 评估结果、日志、预测结果
```

## GitHub 上传建议

当前 `.gitignore` 已忽略：

```text
runs/
outputs/
__pycache__/
*.py[cod]
*.cache
.venv/
venv/
.env
```

建议：

- 如果数据集较大，不建议直接上传 `data/` 和 `data_aug/` 到 GitHub，可在 README 中保留数据集下载说明。
- 如果需要上传训练好的 `best.pt`，可以使用 GitHub Releases，或单独提供网盘链接。
- 如果希望仓库可直接运行，需要确保用户能获取以下内容：
  - `data/IndianMedicinalPlant`
  - `runs/herb_cls/yolo_herb_yolov26_hq_320_hard_aloe/weights/best.pt`

## 常见问题

### 1. 为什么不是目标检测框？

因为当前数据集只有分类目录，没有 bbox 标注。本项目使用 YOLO 的 classification 任务。如果要做框选检测，需要重新标注目标框并改成 YOLO detection 数据格式。

### 2. 为什么测试集准确率高，但外部图片可能不稳定？

模型主要学习当前数据集分布。手机拍摄、网络图片、低分辨率近景、背景差异较大的图片可能超出训练分布。项目已加入低可信判断和芦荟 hard example 微调，但若要进一步提升泛化能力，建议继续补充真实拍摄样本并重新训练。

### 3. 没有 GPU 可以运行吗？

可以。CPU 可以完成推理和网页演示，但训练速度会明显变慢。

### 4. Gradio 启动失败怎么办？

先确认依赖安装：

```powershell
D:\anaconda3\envs\yolov26\python.exe -m pip install -r requirements.txt
```

如果 Gradio 不可用，`app.py` 会尝试启动备用网页服务。

## 技术栈

- Python
- Ultralytics YOLO
- PyTorch
- Gradio
- NumPy / Pandas
- scikit-learn
- Matplotlib
- OpenCV / Pillow

## 说明

本项目用于课程设计、实验展示和草本药材图像分类研究。模型识别结果仅供学习与演示参考，不应作为医学、药学或临床判断依据。
