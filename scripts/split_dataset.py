"""
数据集划分脚本
将 train 文件夹中的图像按 8:1:1 比例重新划分为 train/val/test
"""
import os
import shutil
import random
import tempfile
from pathlib import Path
from collections import defaultdict

# 设置随机种子以保证可重复性
random.seed(42)

# 数据集根目录
dataset_root = Path(r'f:\sjywl\data\IndianMedicinalPlant')
train_dir = dataset_root / 'train'
val_dir = dataset_root / 'val'
test_dir = dataset_root / 'test'

# 图像扩展名
image_extensions = {'.jpg', '.jpeg', '.png', '.bmp'}

# 划分比例
train_ratio = 0.8
val_ratio = 0.1
test_ratio = 0.1


def split_dataset():
    """将数据集按 8:1:1 比例划分"""
    stats = defaultdict(lambda: {'train': 0, 'val': 0, 'test': 0})

    # 遍历所有类别文件夹
    class_folders = sorted([f for f in train_dir.iterdir() if f.is_dir()])

    print(f"找到 {len(class_folders)} 个类别")
    print(f"划分比例: train={train_ratio}, val={val_ratio}, test={test_ratio}")
    print("=" * 60)

    # 创建临时目录用于暂存文件
    temp_root = Path(tempfile.mkdtemp(prefix='dataset_split_', dir=dataset_root))

    try:
        # Step 1: 将 train 下所有文件复制到临时目录
        for class_folder in class_folders:
            class_name = class_folder.name
            temp_class_dir = temp_root / class_name
            temp_class_dir.mkdir(parents=True, exist_ok=True)

            image_files = [
                f for f in class_folder.iterdir()
                if f.is_file() and f.suffix.lower() in image_extensions
            ]

            for f in image_files:
                shutil.copy2(str(f), str(temp_class_dir / f.name))

        # Step 2: 清空 train/val/test 目录
        for d in [train_dir, val_dir, test_dir]:
            if d.exists():
                shutil.rmtree(d)
            d.mkdir(parents=True, exist_ok=True)

        # Step 3: 从临时目录按比例分发到 train/val/test
        temp_class_folders = sorted([f for f in temp_root.iterdir() if f.is_dir()])

        for class_folder in temp_class_folders:
            class_name = class_folder.name

            image_files = [
                f for f in class_folder.iterdir()
                if f.is_file() and f.suffix.lower() in image_extensions
            ]

            random.shuffle(image_files)

            total = len(image_files)
            train_count = int(total * train_ratio)
            val_count = int(total * val_ratio)

            train_files = image_files[:train_count]
            val_files = image_files[train_count:train_count + val_count]
            test_files = image_files[train_count + val_count:]

            # 创建目标子目录
            (train_dir / class_name).mkdir(parents=True, exist_ok=True)
            (val_dir / class_name).mkdir(parents=True, exist_ok=True)
            (test_dir / class_name).mkdir(parents=True, exist_ok=True)

            for file_path in train_files:
                shutil.move(str(file_path), str(train_dir / class_name / file_path.name))
                stats[class_name]['train'] += 1

            for file_path in val_files:
                shutil.move(str(file_path), str(val_dir / class_name / file_path.name))
                stats[class_name]['val'] += 1

            for file_path in test_files:
                shutil.move(str(file_path), str(test_dir / class_name / file_path.name))
                stats[class_name]['test'] += 1

            print(f"{class_name}: 总计 {total} -> train={len(train_files)}, val={len(val_files)}, test={len(test_files)}")

    finally:
        # 清理临时目录
        if temp_root.exists():
            shutil.rmtree(temp_root)

    # 打印统计信息
    print("\n" + "=" * 60)
    print("划分完成！统计信息：")
    print("=" * 60)

    total_train = sum(s['train'] for s in stats.values())
    total_val = sum(s['val'] for s in stats.values())
    total_test = sum(s['test'] for s in stats.values())
    total_all = total_train + total_val + total_test

    print(f"\n总计: {total_all} 张图像")
    print(f"  - Train: {total_train} ({total_train / total_all * 100:.1f}%)")
    print(f"  - Val:   {total_val} ({total_val / total_all * 100:.1f}%)")
    print(f"  - Test:  {total_test} ({total_test / total_all * 100:.1f}%)")

    # 保存统计信息到文件
    stats_file = dataset_root / 'split_stats.txt'
    with open(stats_file, 'w', encoding='utf-8') as f:
        f.write("数据集划分统计\n")
        f.write("=" * 60 + "\n\n")
        f.write(f"总计: {total_all} 张图像\n")
        f.write(f"  - Train: {total_train} ({total_train / total_all * 100:.1f}%)\n")
        f.write(f"  - Val:   {total_val} ({total_val / total_all * 100:.1f}%)\n")
        f.write(f"  - Test:  {total_test} ({total_test / total_all * 100:.1f}%)\n\n")

        f.write("各类别详细统计:\n")
        f.write("-" * 60 + "\n")
        f.write(f"{'类别':<20} {'Train':>8} {'Val':>8} {'Test':>8} {'总计':>8}\n")
        f.write("-" * 60 + "\n")

        for class_name in sorted(stats.keys()):
            s = stats[class_name]
            total = s['train'] + s['val'] + s['test']
            f.write(f"{class_name:<20} {s['train']:>8} {s['val']:>8} {s['test']:>8} {total:>8}\n")

    print(f"\n统计信息已保存到: {stats_file}")


if __name__ == '__main__':
    split_dataset()
